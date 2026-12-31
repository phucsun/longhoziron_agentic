"""Kiểm đầu-cuối trên prompt THẬT (dựng lại từ cache). Tự động cho mọi câu E2, in chi tiết vài câu. python3 trace_check.py [id ...]"""
import io,contextlib,sys,random
ids=sys.argv[1:]
with contextlib.redirect_stdout(io.StringIO()): exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'replay_e2.py')).read())
P=[];
def gen(p,mx,warm=None): r=g0(p,mx,None);P.append((p,mx,r[0]));return r
e2.gen=gen;bad=Counter();n=0
if not ids:
    r=random.Random(3);W=[e['id'] for e in E if not e['A']['sub_em']];ids=[r.choice(W),next(e['id'] for e in E if e['A']['status']=='max_iter'),r.choice([e['id'] for e in E])]
for e in E:
    P.clear();D0=D[e['id']]
    try: e2.parser(D0)
    except LookupError: bad['thiếu cache']+=1;continue
    sub=[x for x in P if x[1]==512];lead=[x for x in P if x[1]==2048];R=e['A']['rounds'];nc=e['A']['n_chunks'];n+=1
    bad['số lượt đọc ≠ truy vấn×chunk']+=len(sub)!=nc*len(R)
    for k,r in enumerate(R):
        S=sub[k*nc:(k+1)*nc];bad['agent không nhận đúng truy vấn']+=any(('**Question:**\n'+r['q']) not in x[0] for x in S);bad['phản hồi thô lệch log']+=[x[2] for x in S]!=r['raw']
        bad['chunk gộp lại thiếu/thừa đoạn']+=k==0 and sorted(int(z) for x in S for z in re.findall(r'(?:^|\n)Paragraph (\d+): ',x[0]))!=list(range(1,len(D0['P'])+1))
        obs=json.dumps(r['found'],indent=2,ensure_ascii=False) if r['found'] else 'No agents found';bad['lead không thấy đủ finding đã log']+=not any(obs in x[0] for x in lead) and k<len(R)-1
    bad['prompt lead đầu ≠ khuôn + câu hỏi (có thứ lạ chèn vào)']+=lead[0][0]!=e2.lead_prompt(D0['q'])
    if e['A']['status']=='answered': bad['lượt trả lời cuối thiếu một finding bất kỳ']+=any(json.dumps(r['found'],indent=2,ensure_ascii=False) not in lead[-1][0] for r in R if r['found'])
    bad['prompt reader ≠ khuôn + chunk + truy vấn']+=any(x[0]!=e2.sub_prompt(c,r['q']) for k,r in enumerate(R) for x,c in zip(sub[k*nc:(k+1)*nc],e2.chunks(D0['ctx'],lambda s:len(s)/3.75,4096)))
    if e['id'] in ids:
        print('\n==',e['id'],'|',e['q'],'\n   vàng',e['gold'][:3],'| trả lời',e['A']['pred'][:120],'| Sub_EM',e['A']['sub_em'],'strict',e['A']['strict'],e['A']['status'],'| đoạn vàng ở chunk',[next(i for i in range(nc) if g.strip() in sub[i][0]) for g in e['gp']],[g.split('\n')[0] for g in e['gp']])
        for r in R[:5]: print('   hỏi:',r['q'][:110],'\n      thô:',[t.replace('\n',' ')[8:90] if 'nknown' not in t[:9] else 'U' for t in r['raw']],'\n      tới lead:',{a:str(d.get('evidence'))[:70]+' → '+str(d.get('answer'))[:40] for a,d in r['found'].items()})
print('\nkiểm tự động',n,'câu; số vi phạm:',dict(bad))
