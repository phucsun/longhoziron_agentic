"""Test tính đúng đắn (unittest, chỉ CPU, không gọi mô hình): python3 test_correctness.py
Ba lớp: so với MÃ GỐC PARSER (upstream_parser/), so với BẢN THAM CHIẾU viết riêng, và bất biến + hồi quy lỗi đã gặp."""
import ast,json,math,os,random,re,sys,types,unittest,logging,string
from collections import Counter
H=os.path.dirname(os.path.abspath(__file__));SUP=os.path.dirname(H);AP=SUP+'/arch_pilot';PP=SUP+'/parser_pilot';UP=H+'/upstream_parser'
os.environ['FAKE']='1';sys.argv=['t'];sys.path[:0]=[AP,PP];os.chdir(AP)
import run as R, p8_closed as P8
def noreader(*a,**k): raise AssertionError('đã gọi mô hình')
P8.gen=noreader
# ---- mã gốc, chỉ rút hàm thuần
def grab(f,names,ns):
    for n in ast.parse(open(f'{UP}/{f}').read()).body:
        if getattr(n,'name',None) in names or (isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None) in names or isinstance(n,ast.AnnAssign) and n.target.id in names): exec(compile(ast.Module([n],[]),f,'exec'),ns)
    return ns
from typing import Any
U=grab('eval.py',{'_normalize_json_arguments','_append_json_tool_call','_parse_xml_parameter_value','_unescape_payload_for_xml','_parse_tool_call_block','parse_tool_calls_from_text','extract_answer','extract_answer_star','SUBAGENT_QUERY_TOOLS'},dict(re=re,json=json,Any=Any))
grab('preprocess_eval_data.py',{'process_sample'},U);grab('reward.py',{'normalize_answer','sub_em_reward','exact_match_reward'},U|dict(string=string)) ;RW=grab('reward.py',{'normalize_answer','sub_em_reward','exact_match_reward'},dict(re=re,string=string))
PR=grab('prompt.py',{'LEAD_AGENT_SYSTEM_PROMPT','LEAD_AGENT_USER_PROMPT','SUBAGENT_USER_PROMPT'},{})
J=lambda f:[json.loads(l) for l in open(f)]
E=J(PP+'/e2.jsonl');CT={f"{s}-{r['index']}":r for s in('hqa','2wiki') for r in json.load(open(f'{PP}/data/{s}_100.json'))};D800=json.load(open('data_2wiki_800.json'))
class Goc(unittest.TestCase):
    def test_prompt(s):
        s.assertEqual(R.SYS.strip(),PR['LEAD_AGENT_SYSTEM_PROMPT'].strip());s.assertEqual(R.SUB.strip(),PR['SUBAGENT_USER_PROMPT'].strip());s.assertEqual(R.TOOL,U['SUBAGENT_QUERY_TOOLS'][0])
        s.assertIn(PR['LEAD_AGENT_USER_PROMPT'].format(question='x').strip(),R.lead_prompt('x'))
    def test_chunk(s):
        tok=types.SimpleNamespace(encode=lambda x:x.split());d=0
        for r in list(CT.values())+D800[:10]:
            g=U['process_sample'](dict(context=r['context'],input='',answers=[]),'a.json',tok,2600)['chunks'];d+=g!=R.chunks(r['context'],lambda x:len(x.split()),2600)
        print('\nchunk khác mã gốc:',d,'/',len(CT)+10,'(mã gốc đếm chunk đầu ít hơn 1 token)');s.assertLessEqual(d,.02*(len(CT)+10))
    def test_tool_call(s):
        bad=[]
        for e in E:
            g=[(c['function']['name'],c['function']['arguments'].get('query')) for c in U['parse_tool_calls_from_text'](e['A']['trace'])[1]]
            if [q for n,q in g if n=='query_agents']!=[r['q'] for r in e['A']['rounds']] or any(n!='query_agents' or not q for n,q in g): bad.append((e['id'],g,[r['q'] for r in e['A']['rounds']]))
        print('\ntool call khác mã gốc:',len(bad),bad[:2]);s.assertEqual(bad,[])
    def test_dap_an_va_diem(s):
        n=0;bad=[]
        for e in E:
            t=e['A']['trace'];g=e['gold'];p=U['extract_answer'](t);q=U['extract_answer_star'](t);v=max(RW['sub_em_reward'](p,g),RW['sub_em_reward'](q,g));bad+=[(e['id'],v,e['A']['sub_em'],p[:80],R.answer(t)[:160])] if int(v)!=e['A']['sub_em'] or p!=R.answer(t) else []
        print('\nđiểm/đáp án khác mã gốc:',bad);s.assertEqual([b for b in bad if int(b[1])!=b[2]],[],'điểm phải giống mã gốc')
    def test_loc_unknown(s):
        def goc(t):   # stop word của mã gốc: chữ unknown/Unknown đầu tiên ở bất kỳ đâu -> None
            if re.search('unknown|Unknown',t): return None
            m=re.search(r'```json\s*(.*?)\s*```',t,re.S) or re.search(r'\{.*\}',t,re.S);j=(m.group(1) if m and m.re.groups else m.group(0) if m else t)
            try: d=json.loads(j)
            except Exception: return 'HỎNG'
            return {k:d[k] for k in('evidence','answer') if d.get(k)} or None
        dif=hong=0
        for e in E:
            for r in e['A']['rounds']:
                for i,t in enumerate(r['raw']):
                    a=goc(t);b=r['found'].get(f'agent_{i}')
                    if a=='HỎNG': hong+=1
                    else: dif+=a!=b
        print('\nphản hồi reader lọc khác mã gốc:',dif,'| JSON hỏng (mã gốc dùng json_repair, chưa so được):',hong);s.assertEqual(dif,0)
# ---- tham chiếu độc lập
def ref_tok(s): return [w for w in re.sub('['+re.escape(string.punctuation)+']','',s.lower()).split() if w not in('a','an','the')]
def ref_bm25(q,docs,k1=1.5,b=.75):
    T=[ref_tok(d) for d in docs];avg=sum(map(len,T))/len(T);o=[]
    for t in T:
        x=0.
        for w in {*ref_tok(q)}:
            f=t.count(w);n=sum(w in u for u in T);x+=math.log((len(T)-n+.5)/(n+.5)+1)*f*(k1+1)/(f+k1*(1-b+b*len(t)/avg))
        o.append(x)
    return o
pas=lambda c:[re.sub(r'^\s*Document \d+:\s*','',p).strip() for p in re.split(r'\n(?=Document \d+:\n)',c) if p.strip()]
class ThamChieu(unittest.TestCase):
    def test_bm25(s):
        n=0
        for e in E[::12]:
            ix=P8.IX(CT[e['id']]['context']);docs=[re.sub(r'^Paragraph \d+: ','',p) for _,p in ix.fl];s.assertEqual([d.strip() for d in docs],pas(CT[e['id']]['context']))
            for r in e['A']['rounds'][:2]:
                for a,b in zip(ix(r['q']),ref_bm25(r['q'],docs)): s.assertAlmostEqual(a,b,places=6)
                n+=1
        print('\nBM25 khớp tham chiếu trên',n,'truy vấn thật')
    def test_doan_vang(s):
        """evidence_idx đánh số từ 0? So tỉ lệ đoạn vàng chứa từ của câu hỏi/đáp án ở lệch −1, 0, +1."""
        o={}
        for w,X in(('14K',[r for i,r in CT.items() if i[0]=='2']),('112K',D800)):
            for d in(-1,0,1):
                h=n=0
                for r in X:
                    P=pas(r['context']);q={*ref_tok(r['input'])}
                    for g in r['evidence_idx']: n+=1;g=int(g)+d;h+=0<=g<len(P) and len({*ref_tok(P[g].split('\n')[0])}&q)>=2
                o[w,d]=round(h/n,2)
        print('\ntiêu đề đoạn vàng trùng ≥2 từ câu hỏi theo độ lệch:',o)
        for w in('14K','112K'): s.assertGreater(o[w,0],4*max(o[w,-1],o[w,1],.01))
    def test_gp_nam_trong_kho(s):
        for e in E: P=pas(CT[e['id']]['context']);s.assertTrue(e['gp'] and all(g.strip() in P for g in e['gp']),e['id'])
    def test_tap_P7_P8(s):
        ids=[r['id'] for r in P8.data('14k')];s.assertEqual(ids[:len(E)],[e['id'] for e in E]);s.assertEqual((len(ids),len(set(ids))),(256,256))
        x=P8.data('112k');s.assertEqual(len({r['id'] for r in x}),24);s.assertFalse({r['q'] for r in x}&{r['input'] for r in CT.values()})
# ---- công cụ R5/RA
def st(): return dict(seen=set(),ch=set(),calls=0,rin=0,rout=0,led=0,esc=0,lin=0)
CTX=lambda n,f=lambda i:f'Title{i}\nalpha beta word{i} common text here':'\n\n'.join(f'Document {i}:\n{f(i)}' for i in range(1,n+1))
class CongCu(unittest.TestCase):
    def test_hoi_quy_R5_dung_5(s):
        """Hồi quy lỗi Codex 25: bản đầu trả tới 10 đoạn."""
        def check(obs):
            for e in E[:40]:
                ix=P8.IX(CT[e['id']]['context']);z=st();old=set()
                for r in e['A']['rounds']:
                    F=obs(ix,r['q'],z);k={int(a.split('_')[1]) for a in F}
                    if len(F)>5 or k&old: return False
                    old|=k
            return True
        s.assertTrue(check(P8.obsR5))
        src=open('p8_closed.py').read();src=src[src.index('def obsR5'):src.index('def read')];bug=src.replace("st['seen']|=set(new)","old=[j for j in O[:5] if j in st['seen']];st['seen']|=set(new)").replace('for j in new}','for j in new+old}');s.assertNotEqual(src,bug)
        ns={};exec(bug,ns);s.assertFalse(check(ns['obsR5']),'test phải bắt được bản lỗi')
    def test_R5_dung_top5_chua_dua(s):
        for e in E[::10]:
            C=CT[e['id']]['context'];ix=P8.IX(C);z=st();given=set();docs=pas(C)
            for r in e['A']['rounds']:
                S=ref_bm25(r['q'],docs);want=[docs[j] for j in sorted(range(len(docs)),key=lambda j:(-round(S[j],9),j)) if S[j]>1e-12 and docs[j] not in given][:5]
                got=[re.sub(r'^Paragraph \d+: ','',v['evidence']).strip() for v in P8.obsR5(ix,r['q'],z).values()];s.assertEqual(got,want);given|=set(want)
    def test_bien(s):
        for n in(1,3,5,6):
            ix=P8.IX(CTX(n));z=st();s.assertEqual(len(P8.obsR5(ix,'alpha',z)),min(5,n));s.assertEqual(len(P8.obsR5(ix,'alpha',z)),max(0,n-5));s.assertEqual(P8.obsR5(ix,'alpha',z),{})
        s.assertEqual(P8.obsR5(P8.IX(CTX(4)),'zzz',st()),{});s.assertEqual(P8.obsR5(P8.IX(CTX(4)),'',st()),{})
    def test_doan_trung_noi_dung(s):
        ix=P8.IX(CTX(8,lambda i:'Same\nalpha beta gamma'));F=P8.obsR5(ix,'alpha',st());s.assertEqual(len(F),5)   # trùng nội dung vẫn tính là đoạn riêng: hành vi đã biết
    def test_RA(s):
        """RA với reader giả: chỉ đọc chunk đủ ngưỡng; sổ chỉ chứa đoạn thật được trích; không đọc lại khi mọi đoạn khớp đã ở trong sổ; leo thang khi rỗng."""
        ctx=CTX(60,lambda i:f'Title{i}\n'+('needle haystack value forty two exactly here ' if i==7 else '')+f'filler{i} '*120);ix=P8.IX(ctx);calls=[]
        def g(p,mx):
            calls.append(p);return '```json\n{"evidence":"needle haystack value forty two exactly here","answer":"42"}\n```' if 'needle haystack' in p.split('**Question:**')[0] else 'Unknown'
        P8.gen=g
        try:
            z=st();F=P8.obsRA(ix,'needle haystack',z);s.assertEqual(len(calls),1);s.assertEqual({ix.fl[j][1].split(':')[0] for j in z['seen']},{'Paragraph 7'})
            F=P8.obsRA(ix,'needle haystack',z);s.assertEqual(len(calls),1,'không được đọc lại');s.assertTrue(list(F)[0].startswith('passage_') and len(F)==1)
            calls.clear();P8.obsRA(ix,'khongco',z);s.assertEqual(len(calls),len(ix.K),'rỗng thì đọc hết')
        finally: P8.gen=noreader
    def test_nguong_RA(s):
        """Chunk có điểm tương đối giữa 0,7 và 0,9 phải được đọc, dưới 0,7 thì không. Bắt đột biến đổi ngưỡng."""
        class IX(types.SimpleNamespace):
            def __call__(z,q): return [10.,8.,6.]
        def doc(src=None):
            ns=dict(vars(P8));got=[]
            if src: exec(src,ns);f=ns['obsRA']
            else: f=types.FunctionType(P8.obsRA.__code__,ns)
            ns['read']=lambda ix,q,I,z:(got.append(list(I)),{'agent_0':{'evidence':'x'}})[1]
            f(IX(K=['c0','c1','c2'],fl=[(0,'a'),(1,'b'),(2,'c')],N=3),'q',st());return got[0]
        s.assertEqual(doc(),[0,1]);src=open('p8_closed.py').read();src=src[src.index('def obsRA'):src.index('def run')]
        for v,w in(('.9',[0]),('.5',[0,1,2])): s.assertEqual(doc(src.replace('>=.7*m','>='+v+'*m')),w)
    def test_khong_ro_trang_thai(s):
        """Hai câu chạy liên tiếp phải cho cùng kết quả như chạy riêng; R5 không gọi reader (max 512)."""
        def g(p,mx): s.assertEqual(mx,2048);n=p.count('<tool_response>\n');return '</think>\n<answer>x</answer>' if n>=2 else f'<tool_call>\n<function=query_agents>\n<parameter=query>\n{["film director","born"][n]}\n</parameter>\n</function>\n</tool_call>'
        P8.gen=g
        try:
            d=P8.data('14k')[:2];a=P8.run(d[1],'R5');P8.run(d[0],'R5');b=P8.run(d[1],'R5')
            for k in('rounds','trace','pred','np'): s.assertEqual(a[k],b[k])
            s.assertEqual(a['calls'],0);s.assertEqual(len(a['rounds']),2)
        finally: P8.gen=noreader
    def test_khong_dua_gold_vao_loi_nhac(s):
        seen=[]
        P8.gen=lambda p,mx:(seen.append(p),'<answer>q</answer>')[1]
        try: r=dict(P8.data('14k')[0]);r['a']=['ZZGOLDZZ'];P8.run(r,'R5');P8.run(r,'RA');s.assertFalse(any('ZZGOLDZZ' in p for p in seen))
        finally: P8.gen=noreader
class Diem(unittest.TestCase):
    def test_khong_tra_loi_khong_duoc_diem(s):
        """'No answer found' chứa 'no' → bộ chấm GỐC cho điểm câu có đáp án 'no'. Phải biết và báo riêng."""
        s.assertEqual(R.sub_em('No answer found',['no']),True);s.assertEqual(R.strict('No answer found',['no']),False)
        n=[e['id'] for e in E if e['A']['pred']=='No answer found' and e['A']['sub_em']];print('\nE2 được điểm dù không trả lời:',n)
        n=[e['id'] for e in E if e['A']['sub_em'] and not e['A']['strict']];print('E2 đúng Sub_EM nhưng sai strict:',len(n),n)
        short=[(i,r['answers']) for i,r in CT.items() if any(len(ref_tok(a) and ''.join(ref_tok(a)))<=2 for a in r['answers'])];print('câu có đáp án ≤2 ký tự:',len(short),short[:6])
class PhatLai(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        sys.argv=['t','e2'];import p7_supp as M;c.M=M;sys.argv=['t']
    def test_bien(s):
        M=s.M
        for x in M.Q[:40]:
            a=M.play(x,'chunk',1);s.assertEqual((a['evk'],a['uqk'],a['brk'],a['fullk'],a['rd']),(a['ev'],a['uq'],a['br'],a['full'],a['all']))
            z=M.play(x,'chunk',0);s.assertEqual((z['evk'],z['uqk'],z['rd'],z['cold'],z['warm']),(0,0,0,0,0));s.assertFalse(z['fullk'])
            y=dict(x,R=x['R'][:1])
            for f in(.1,.5): s.assertEqual(M.play(y,'phandu',f),M.play(y,'doan',f),'sổ rỗng thì phần dư = BM25 đoạn')
            for f in(.1,.25,.5): r=M.play(x,'phandu',f);s.assertEqual(r['rd'],math.ceil(f*x['n'])*len(x['R']));s.assertLessEqual(r['uqk'],r['uq']);s.assertLessEqual(r['warm'],r['cold']+1e-9)
    def test_so_da_gui(s):
        """Đoạn tốt nhất đã gửi ở lượt 1 thì lượt 2 phải sang chunk 1. Bắt đột biến quên cập nhật sổ."""
        M=s.M;w=dict(n=2,ch=[0,1],ps=['A','B'],sq=[1,1],gp={'A','B'},br=set(),ct=[1,1],R=[([2,1],[2,1],[{'A'},{'B'}])]*2)
        s.assertEqual(M.play(w,'phandu',.5)['uqk'],2);s.assertEqual(M.play(w,'doan',.5)['uqk'],1)
        src=open('p7_supp.py').read();src=src[src.index('def play'):src.index('def table')];b=src.replace('seen|=E[i];','');s.assertNotEqual(src,b);ns=dict(vars(M));exec(b,ns);s.assertEqual(ns['play'](w,'phandu',.5)['uqk'],1)
class CheDoP7(unittest.TestCase):
    def test_hoi_quy_kho_800_doan(s):
        """Hồi quy lỗi Codex 26: chế độ P7 tách chunk bằng nhãn Document → kho sụp còn 1 phần tử/chunk. Reader giả trích nguyên văn đoạn vàng."""
        import tempfile
        ds=P8.data('112k')[:3];BY={r['index']:r for r in D800};f=tempfile.NamedTemporaryFile('w',suffix='.jsonl',delete=False);G={}
        for d in ds:
            r=BY[d['id']];P=pas(r['context']);gp=[P[int(g)] for g in r['evidence_idx']];G[d['id']]=set(gp);K=P8.IX(r['context']).K
            raw=['```json\n'+json.dumps(dict(evidence=next(g for g in gp if g in k),answer='x'))+'\n```' if any(g in k for g in gp) else 'Unknown' for k in K]
            f.write(json.dumps(dict(id=d['id'],rounds=[dict(q=d['q'],raw=raw)]))+'\n')
        f.close();os.environ['P7F']=f.name;sys.argv=['t','p7'];src=open('p7_supp.py').read()
        M={'__name__':'m'};exec(src,M)
        for x in M['Q']:
            s.assertEqual(len(x['ps']),800);s.assertTrue(x['gp']<=set(x['ps']));s.assertEqual(x['gp'],G[x['id']]);r=M['play'](x,'chunk',1);s.assertGreater(r['uq'],0)
        old=open(H+'/snapshot_20261226/arch_pilot/p7_supp.py').read().replace("J('p7.jsonl')",f"J({f.name!r})");O={'__name__':'m'};exec(old,O);s.assertLess(max(len(x['ps']) for x in O['Q']),100,'test phải bắt được bản lỗi');sys.argv=['t']
if __name__=='__main__': unittest.main(verbosity=1)
