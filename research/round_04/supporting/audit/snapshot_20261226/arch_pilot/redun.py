"""Chỉ CPU, trace E2 nhánh A. (1) Phân loại câu trích lặp. (2) Trước khi gọi agent, lịch sử chunk có giúp đoán lượt đọc cho BẰNG CHỨNG MỚI không, so với BM25?
Mới = trích ít nhất một đoạn nguồn chưa từng tới từ chunk đó. Lặp hoàn toàn cùng đoạn nguồn, câu khác = 'cùng đoạn, ý khác'."""
from common import *
import io,contextlib,math,random
from collections import Counter
src=open('cost.py').read();exec(re.search(r"STOP=.*",src)[0])
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
c=Counter();X=[];qs=lambda q:set(norm(q).split())-STOP
for e in E:
    K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);T=[Counter(norm(k).split()) for k in K];N=len(T);df=Counter(w for t in T for w in t);L=sum(sum(t.values()) for t in T)/N;GP={p.strip() for p in e['gp']}
    seen=[dict() for _ in K];hist=[[] for _ in K];Qp=[]
    for r in e['A']['rounds']:
        S=[sum(math.log(1+(N-df[w]+.5)/(df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/L)) for w in set(norm(r['q']).split()) if t[w]) for t in T];m=max(S) or 1
        q=qs(r['q']);dq=1-max((len(q&p)/max(1,len(q|p)) for p in Qp),default=0);nw=q-set().union(*Qp) if Qp else q
        for i,t in enumerate(r['raw']):
            d=None if re.match(r'\W*unknown\W*$',t.strip(),re.I) else parse_sub(t);ev=norm(str((d or {}).get('evidence') or ''));ps=paras(str((d or {}).get('evidence') or ''),K[i]) if ev else set();a=norm(str((d or {}).get('answer') or ''));new=any(p not in seen[i] for p in ps)
            if ev and ps:
                k='mới: đoạn nguồn chưa từng gửi' if new else ('lặp y nguyên câu và trả lời' if any((ev,a)==z for p in ps for z in seen[i][p]) else 'lặp câu, trả lời khác' if any(ev in z[0] or z[0] in ev for p in ps for z in seen[i][p]) else 'cùng đoạn, câu khác')
                c[k]+=1;c[k+' | đoạn vàng']+=bool(ps&GP)
                # đáp án vàng xuất hiện lần đầu trong một câu trích lặp đoạn?
                if not new: c['cùng đoạn/lặp nhưng lần đầu mang chuỗi đáp án vàng']+=any(len(norm(g))>2 and norm(g) in ev+' '+a and not any(norm(g) in z[0]+' '+z[1] for p in ps for z in seen[i].get(p,[])) for g in e['gold'])
            if hist[i]:
                srcw=set().union(*(set(norm(p).split()) for p in seen[i])) if seen[i] else set()
                left=set(T[i])-srcw;nwhit=len([w for w in q if w in left])/max(1,len(q))   # từ của truy vấn còn nằm NGOÀI các đoạn đã gửi
                X.append(dict(id=e['id'],bm=S[i]/m,ans=any(hist[i]),nans=sum(hist[i]),sil=sum(not h for h in hist[i]),dq=dq,out=nwhit,y=int(new),g=int(bool(ps&GP) and new),any=int(bool(ps))))
            for p in ps: seen[i].setdefault(p,[]).append((ev,a))
            hist[i].append(bool(ps))
        Qp.append(q)
print(len(E),'câu');[print('  ',v,k) for k,v in sorted(c.items())]
print('lượt đọc lại chunk (từ truy vấn 2):',len(X),'| có trích',sum(x['any'] for x in X),'| có bằng chứng MỚI',sum(x['y'] for x in X),'| đoạn vàng mới',sum(x['g'] for x in X))
for nm,f in(('chunk từng trả lời',lambda x:x['ans']),('chunk luôn im lặng',lambda x:not x['ans'])): Y=[x for x in X if f(x)];print('  ',nm,len(Y),f"có trích {100*sum(x['any'] for x in Y)/len(Y):.0f}% | MỚI {100*sum(x['y'] for x in Y)/len(Y):.0f}%")
def auc(k,y,Y): 
    p=[k(x) for x in Y if x[y]];n=[k(x) for x in Y if not x[y]];return sum((a>b)+.5*(a==b) for a in p for b in n)/len(p)/len(n)
# hồi quy logistic, kiểm chéo theo câu
def fit(Z,y,n=300):
    w=[0]*len(Z[0]);
    for _ in range(n):
        g=[0]*len(w)
        for z,t in zip(Z,y):
            p=1/(1+math.exp(-max(-30,min(30,sum(a*b for a,b in zip(w,z))))))
            for j,b in enumerate(z): g[j]+=(t-p)*b
        w=[a+1.5*b/len(Z)-.0005*a for a,b in zip(w,g)]
    return w
FT={'BM25':lambda x:[1,x['bm']],'BM25 + lịch sử':lambda x:[1,x['bm'],x['ans'],min(x['nans'],3)/3,min(x['sil'],3)/3,x['dq'],x['out']],'chỉ "từ nằm ngoài đoạn đã gửi"':lambda x:[1,x['out']]}
ids=sorted({x['id'] for x in X});random.Random(0).shuffle(ids);F=[set(ids[i::5]) for i in range(5)]
for y,l in(('y','bằng chứng MỚI'),('g','đoạn vàng MỚI')):
    P_={}
    for nm,f in FT.items():
        sc={}
        for h in F:
            tr=[x for x in X if x['id'] not in h];w=fit([f(x) for x in tr],[x[y] for x in tr])
            for j,x in enumerate(X):
                if x['id'] in h: sc[j]=sum(a*b for a,b in zip(w,f(x)))
        for j,x in enumerate(X): x['_']=sc[j]
        O=sorted(X,key=lambda x:-x['_']);tot=sum(x[y] for x in X);P_[nm]=[sc[j] for j in range(len(X))];print(l,'|',nm,f"AUC {auc(lambda x:x['_'],y,X):.3f} | giữ khi đọc lại 25/50/75%:",[f"{100*sum(x[y] for x in O[:int(b*len(O))])/tot:.0f}" for b in(.25,.5,.75)])
    d=[];by={i:[j for j,x in enumerate(X) if x['id']==i] for i in ids};RR=random.Random(1)
    for _ in range(200):
        J=[j for i in RR.choices(ids,k=len(ids)) for j in by[i]];pp=[j for j in J if X[j][y]];nn=RR.sample([j for j in J if not X[j][y]],300)
        if not pp: continue
        A=lambda s:sum((s[a]>s[b])+.5*(s[a]==s[b]) for a in pp for b in nn)/len(pp)/len(nn);d.append(A(P_['BM25 + lịch sử'])-A(P_['BM25']))
    d.sort();print('   chênh AUC (lịch sử − BM25) CI95 theo câu:',f'[{d[5]:+.3f}; {d[-6]:+.3f}]')
