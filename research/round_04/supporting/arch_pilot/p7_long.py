"""P7 · PARSER (đã sửa lỗi unknown, như B1) ở 112K (800 đoạn, ~26 chunk), 24 câu 2Wiki. Ghi mọi phản hồi, rồi PHÁT LẠI:
nếu mỗi truy vấn chỉ đọc top-k chunk theo BM25 thì mất bao nhiêu lượt trích đoạn vàng. Tiêu chí ở CRITERIA.md. python p7_long.py [n] [giờ tối đa]"""
from common import *
import math,random,time
from collections import Counter
from run import lead_prompt,sub_prompt,after,HINT,calls
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
N=int(sys.argv[1]) if len(sys.argv)>1 else 24;HMAX=float(sys.argv[2]) if len(sys.argv)>2 else 4
D=[r for r in json.load(open('data_2wiki_800.json'))];random.Random(7).shuffle(D);old={r['input'] for r in json.load(open(P+'/data/2wiki_100.json'))};D=[r for r in D if r['input'] not in old][:N]
OUT='p7.jsonl' if not FAKE else '/dev/null';done={json.loads(l)['id'] for l in open(OUT)} if os.path.exists(OUT) and not FAKE else set();t0=time.time()
ck=lambda c:chunks(c,lambda s:len(s)/3.75,4096)
def run(r):
    K=ck(r['context']);seq=lead_prompt(r['input']);R=[];txt='';st='max_iter'
    for _ in range(16):
        o=gen(seq,2048).rstrip();txt+=o;q=calls(o)
        if not q:
            if answer(o)!='No answer found': st='answered';break
            seq+=after(o,HINT,False);continue
        obs=[]
        for x in q:
            S=[gen(sub_prompt(k,x),512) for k in K];F={f'agent_{i}':d for i,t in enumerate(S) if not re.match(r'\W*unknown',t,re.I) and (d:=parse_sub(t))}
            R.append(dict(q=x,raw=S));obs.append(json.dumps(F,indent=2,ensure_ascii=False) if F else 'No agents found relevant information for this query.')
        seq+=after(o,'\n</tool_response>\n<tool_response>\n'.join(obs),True)
        if len(seq)>55000: st='context_full';break
    return dict(id=r['index'],q=r['input'],gold=r['answers'],status=st,pred=answer(txt),trace=txt,rounds=R,n=len(K))
for r in D:
    if r['index'] in done: continue
    if time.time()-t0>HMAX*3600: print('hết giờ',flush=True);break
    t=time.time();o=run(r);o['s']=round(time.time()-t);print(o['id'],o['status'],len(o['rounds']),'truy vấn',o['n'],'chunk',o['s'],'s |',o['pred'][:60],'| vàng',str(o['gold'])[:50],flush=True)
    if not FAKE: open(OUT,'a').write(json.dumps(o,ensure_ascii=False)+'\n')
if FAKE: sys.exit()
X=[json.loads(l) for l in open(OUT)];BY={r['index']:r for r in D};H=[];un=tot=0;G=lambda g:g if isinstance(g,list) else eval(g)
for o in X:
    r=BY[o['id']];K=ck(r['context']);T=[Counter(norm(k).split()) for k in K];n=len(K);df=Counter(w for t in T for w in t);L=sum(sum(t.values()) for t in T)/n
    ps=[p.strip() for p in re.split(r'(?:^|\n)Document \d+:\n',r['context']) if p.strip()];gp={ps[int(g)] for g in r['evidence_idx']}
    for z in o['rounds']:
        S=[sum(math.log(1+(n-df[w]+.5)/(df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/L)) for w in set(norm(z['q']).split()) if t[w]) for t in T];rk={i:j for j,i in enumerate(sorted(range(n),key=lambda i:-S[i]))}
        for i,t in enumerate(z['raw']):
            tot+=1;u=bool(re.match(r'\W*unknown',t,re.I));un+=u
            if not u:
                for p in paras(str((parse_sub(t) or {}).get('evidence') or ''),K[i])&gp: H.append((o['id'],p,rk[i]/n,rk[i]))
print(len(X),'câu | Sub_EM',sum(bool(sub_em(o['pred'],G(o['gold']))) for o in X),'| im lặng',f'{100*un/max(1,tot):.0f}%','| lượt trích vàng',len(H))
al={(a,b) for a,b,*_ in H};I=sorted({h[0] for h in H});R=random.Random(0)
for f in(.1,.25,.5,.75):
    c=lambda J:[h[2]<f for j in J for h in H if h[0]==j];v=c(I);z=sorted(sum(y)/len(y) for y in (c(R.choices(I,k=len(I))) for _ in range(2000)) if y)
    print(f'BM25 đọc {100*f:.0f}%: giữ lượt trích vàng {100*sum(v)/len(v):.0f}% [{100*z[len(z)//40]:.0f};{100*z[-len(z)//40]:.0f}] | đoạn vàng còn tới được {len({(a,b) for a,b,x,_ in H if x<f})}/{len(al)}')
