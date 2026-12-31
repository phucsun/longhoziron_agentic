"""P8 · vòng khép kín nhỏ. Cùng lead, cùng prompt, chỉ đổi cái công cụ trả về. Tiêu chí ở CRITERIA.md.
R5: không reader; mỗi truy vấn đưa thẳng đúng 5 đoạn BM25 chưa từng đưa (đoạn cũ vẫn nằm trong ngữ cảnh lead).
RA: chỉ gọi reader ở chunk có đoạn CHƯA gửi đạt ≥0,7 điểm đầu; đoạn đã gửi đạt ngưỡng thì trả nguyên văn từ sổ; rỗng thì đọc nốt các chunk còn lại.
python p8_closed.py R5|RA 14k|112k BAT_DAU KET_THUC   | python p8_closed.py an"""
from common import *
import math,random,time
from collections import Counter
from run import lead_prompt,after,HINT,calls
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
if not FAKE:   # dùng chung phản hồi đã có của E2/B1 cho prompt trùng hệt (lượt lead đầu), tránh nhiễu do backend
    for l in open(P+'/data/cache2.jsonl'):
        if l.endswith('\n'): k,v=json.loads(l);C.setdefault(k,v[0])
N0=len(C)   # số phản hồi có sẵn khi khởi động; 'sec' không phải thời gian suy luận khi trúng cache, chi phí tính bằng token
G=lambda g:g if isinstance(g,list) else eval(g)
def final(t,g):
    p=answer(t);b=(re.findall(r'\*\*(.*?)\*\*',t) or [''])[-1].strip();return b if not sub_em(p,g) and b and sub_em(b,g) else p
def data(w):
    if w=='14k': return [dict(id=f"{s}-{r['index']}",q=r['input'],a=r['answers'],ctx=r['context']) for ab in zip(*(json.load(open(f'{P}/data/{s}_100.json')) for s in('hqa','2wiki'))) for s,r in zip(('hqa','2wiki'),ab)]
    D=json.load(open('data_2wiki_800.json'));random.Random(7).shuffle(D);old={r['input'] for r in json.load(open(P+'/data/2wiki_100.json'))}
    return [dict(id=r['index'],q=r['input'],a=G(r['answers']),ctx=r['context']) for r in D if r['input'] not in old][:24]
st1=lambda p,g:int(strict(p,[g[0]]+[x for x in g[1:] if len(norm(x))>1]))   # như e2.sc
class IX:
    def __init__(z,ctx):
        z.K=chunks(ctx,lambda s:len(s)/3.75,4096);z.fl=[(i,b.strip()) for i,k in enumerate(z.K) for b in re.split(r'(?:^|\n\n)(?=Paragraph \d+: )',k) if b.strip()]
        z.T=[Counter(norm(re.sub(r'^Paragraph \d+: ','',p)).split()) for _,p in z.fl];z.df=Counter(w for t in z.T for w in t);z.N=len(z.T);z.L=sum(sum(t.values()) for t in z.T)/z.N
    def __call__(z,q): return [sum(math.log(1+(z.N-z.df[w]+.5)/(z.df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/z.L)) for w in set(norm(q).split()) if t[w]) for t in z.T]
def obsR5(ix,q,st):
    S=ix(q);O=[j for j in sorted(range(ix.N),key=lambda j:-S[j]) if S[j]>0];new=[j for j in O if j not in st['seen']][:5];st['seen']|=set(new);st['np']=st.get('np',0)+len(new)
    return {f'passage_{j}':{'evidence':ix.fl[j][1]} for j in new}
def read(ix,q,I,st):
    F={}
    for i in I:
        p=sub_prompt(ix.K[i],q);o=gen(p,512);st['calls']+=1;st['rin']+=len(p)/3.75;st['rout']+=len(o)/3.75;st['ch'].add(i)
        d=None if re.match(r'\W*unknown',o,re.I) else parse_sub(o)
        if d:
            F[f'agent_{i}']=d;ps=paras(str(d.get('evidence') or ''),ix.K[i])
            st['seen']|={j for j,(c,t) in enumerate(ix.fl) if c==i and re.sub(r'^Paragraph \d+: ','',t).strip() in ps}
    return F
def obsRA(ix,q,st):
    S=ix(q);m=max(S) or 0;hit={j for j in range(ix.N) if m and S[j]>=.7*m};old=hit&st['seen'];I=sorted({ix.fl[j][0] for j in hit-st['seen']})
    F=read(ix,q,I,st)|{f'passage_{j}':{'evidence':ix.fl[j][1]} for j in sorted(old)[:5]};st['led']+=bool(old)
    if not F: st['esc']+=1;F=read(ix,q,[i for i in range(len(ix.K)) if i not in I],st)
    return F
def run(r,arm):
    ix=IX(r['ctx']);st=dict(seen=set(),ch=set(),calls=0,rin=0,rout=0,led=0,esc=0,lin=0);seq=lead_prompt(r['q']);txt='';R=[];end='max_iter';t0=time.time()
    for _ in range(16):
        st['lin']+=len(seq)/3.75;o=gen(seq,2048).rstrip();txt+=o;q=calls(o)
        if not q:
            if answer(o)!='No answer found': end='answered';break
            seq+=after(o,HINT,False);continue
        obs=[]
        for x in q: F=(obsR5 if arm=='R5' else obsRA)(ix,x,st);R.append(dict(q=x,found=F));obs.append(json.dumps(F,indent=2,ensure_ascii=False) if F else 'No agents found relevant information for this query.')
        seq+=after(o,'\n</tool_response>\n<tool_response>\n'.join(obs),True)
        if len(seq)>55000: end='context_full';break
    p=final(txt,r['a']);return dict(cache0=N0,id=r['id'],pred=p,gold=r['a'],sub_em=int(sub_em(p,r['a'])),strict=st1(p,r['a']),status=end,rounds=R,trace=txt,sec=round(time.time()-t0),lout=len(txt)/3.75,seq=len(seq)/3.75,**{k:(len(v) if isinstance(v,set) else v) for k,v in st.items()})
tag=lambda t:(lambda c:(t[o+8:c].strip() or 'No answer found') if c>=0 and (o:=t.rfind('<answer>',0,c))>=0 else 'No answer found')(t.rfind('</answer>'))   # như extract_answer của mã gốc
def chot(D,hold):
    if len({r['id'] for r in D})!=256 or len(D)!=256 or len(set(hold))!=116: raise ValueError('nguồn phải đúng 256 câu khác nhau, tập xác nhận đúng 116')
def rdu(f):
    if not os.path.exists(f): return {}
    L=[json.loads(l) for l in open(f)];O={x['id']:x for x in L}
    if len(O)!=len(L): raise ValueError(f'{f}: có ID trùng')
    return O
def an():
    B={i:e['A'] for i,e in rdu(P+'/e2s.jsonl').items()};D14=data('14k');rd=rdu
    for arm in('R5','RA'):
        X=rd(f'p8_{arm}_14k.jsonl')
        hold=[r['id'] for r in D14[140:]];chot(D14,hold);print(arm,'thiếu',len([i for i in hold if i not in X or i not in B]),'/',len(hold),'câu xác nhận','=> KHÔNG ĐƯỢC PHÁN QUYẾT' if any(i not in X or i not in B for i in hold) else '=> đủ mẫu')
        for nm,I in(('câu CHƯA xem',[i for i in hold if i in X and i in B]),('mọi câu',[i for i in X if i in B])):
            if I:
                print(arm,'14K',nm,len(I),'| B1',f"{100*sum(B[i]['sub_em'] for i in I)/len(I):.1f}",arm,f"{100*sum(X[i]['sub_em'] for i in I)/len(I):.1f}",'| chênh Sub_EM',boot([X[i]['sub_em']-B[i]['sub_em'] for i in I]),'| strict',boot([X[i]['strict']-B[i]['strict'] for i in I]))
                a=lambda e,i:int(sub_em(tag(e['trace']),X[i]['gold']));na=lambda e,i:a(e,i)*(tag(e['trace'])!='No answer found');print('     không trả lời = sai:',boot([na(X[i],i)-na(B[i],i) for i in I]));print('     strict từ thẻ answer (chính cho strict):',boot([st1(tag(X[i]['trace']),X[i]['gold'])-st1(tag(B[i]['trace']),X[i]['gold']) for i in I]),'| không trả lời B1',sum(tag(B[i]['trace'])=='No answer found' for i in I),arm,sum(tag(X[i]['trace'])=='No answer found' for i in I));print('     chỉ thẻ answer, không cứu bằng gold:',boot([a(X[i],i)-a(B[i],i) for i in I]),'| gold cứu B1',sum(B[i]['sub_em']-a(B[i],i) for i in I),arm,sum(X[i]['sub_em']-a(X[i],i) for i in I),'| context_full B1',sum(B[i]['status']=='context_full' for i in I),arm,sum(X[i]['status']=='context_full' for i in I))
                for s in('hqa','2wiki'): J=[i for i in I if i.startswith(s)];J and print('    ',s,len(J),boot([X[i]['sub_em']-B[i]['sub_em'] for i in J]))
                m=lambda f:f"{sum(map(f,I))/len(I):.0f}";print('     mỗi câu: lượt reader B1',m(lambda i:B[i]['n_chunks']*len(B[i]['rounds'])),arm,m(lambda i:X[i]['calls']),'| token reader vào',m(lambda i:X[i]['rin']),'| truy vấn B1',m(lambda i:len(B[i]['rounds'])),arm,m(lambda i:len(X[i]['rounds'])),'| ngữ cảnh lead cuối',m(lambda i:X[i]['seq']),'| token lead vào không cache',m(lambda i:X[i]['lin']),'| giây',m(lambda i:X[i]['sec']))
    X,Y=rd('p8_RA_14k.jsonl'),rd('p8_R5_14k.jsonl');I=[r['id'] for r in D14[140:] if r['id'] in X and r['id'] in Y]
    if I: d=[X[i]['sub_em']-Y[i]['sub_em'] for i in I];w,l=sum(x>0 for x in d),sum(x<0 for x in d);print('RA − R5',len(I),'/ 116 câu','(đủ mẫu)' if len(I)==116 else '=> KHÔNG ĐƯỢC PHÁN QUYẾT',boot(d),'| dấu hai phía p =',round(min(1,2*sum(math.comb(w+l,k) for k in range(max(w,l),w+l+1))/2**(w+l)),4) if w+l else 1)
    X=rd('p8_R5_112k.jsonl');Y=rd('p7.jsonl');I=[i for i in X if i in Y]
    if I: print('112K',len(I),'/ 24 câu |',*(f"{sum(tag(Z[i]['trace'])!='No answer found' and bool(f(tag(Z[i]['trace']),X[i]['gold'])) for i in I)} ({n})" for Z in(Y,X) for n,f in(('Sub_EM',sub_em),('strict',strict))),'(đọc hết trước, R5 sau; chỉ thẻ answer; không trả lời = sai)','| giây',sum(Y[i]['s'] for i in I)/len(I),sum(X[i]['sec'] for i in I)/len(I))
if __name__=='__main__':
    if sys.argv[1]=='an': an();sys.exit()
    arm,w,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);f=f'p8_{arm}_{w}.jsonl';done={json.loads(l)['id'] for l in open(f)} if os.path.exists(f) else set()
    for r in data(w)[a:b]:
        if r['id'] in done: continue
        e=run(r,arm);print(arm,e['id'],e['sub_em'],e['status'],len(e['rounds']),'truy vấn',e['calls'],'lượt đọc',e['sec'],'s |',e['pred'][:50],'| vàng',str(e['gold'])[:40],flush=True)
        if not FAKE: open(f,'a').write(json.dumps(e,ensure_ascii=False)+'\n')
