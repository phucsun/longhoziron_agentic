import json,random,collections
R=[json.loads(l) for l in open('ep23_c.jsonl')];g=collections.defaultdict(list)
for r in R:g[r['seed']].append(r)
S=sorted(g);q=random.Random(0);BS=[q.choices(S,k=len(S)) for _ in range(2000)]
def ci(f):
    v=sorted(f(b) for b in BS);return f'{f(S):+.2f} [{v[50]:+.2f};{v[1949]:+.2f}]'
def pc(ss,m,k='con'):
    L=[r for s in ss for r in g[s]];return 100*sum((r['can']-r[m]['con']) if r[m] else 0 for r in L)/sum(r['can'] for r in L)
iv=lambda ss,m:(lambda L:100*sum(bool(r[m] and r[m]['inv']) for r in L)/len(L))([r for s in ss for r in g[s]])
for m in('mien-o','mien-c','mien-gt','f5b-o','f5b-c'):print('vi phạm bất biến % ca',m,ci(lambda b:iv(b,m)),'| cơ chế có vi phạm',sum(any(r[m] and r[m]['inv'] for r in g[s]) for s in S))
for a,b in(('mien-c','mien-gt'),('f5b-c','f5b-gt'),('mien-c','mien-o'),('f5b-c','f5b-o'),('mien-c','mien-t'),('mien-c','nay')):
    d=[pc([s],a)-pc([s],b) for s in S];print('Δ hư hại gỡ được',a,'−',b,ci(lambda x:pc(x,a)-pc(x,b)),'| cơ chế hơn/kém',sum(x>1e-9 for x in d),sum(x<-1e-9 for x in d),'| bỏ một cơ chế: thấp nhất %.2f'%min(pc([s for s in S if s!=z],a)-pc([s for s in S if s!=z],b) for z in S))
Q=[json.loads(l) for l in open('ep19_e23.jsonl')];h=collections.defaultdict(list)
for r in Q:h[r['seed']].append(r)
def st(ss,k):
    X=[r[k] for s in ss for r in h[s] if r[k]];can=sum(r['khong|None|0'][0] for s in ss for r in h[s]);return 100*sum(x[1] for x in X)/can,100*sum(x[3] for x in X)/max(1,sum(x[2] for x in X)),sum(x[3] for x in X)
for a,b in(('tap|mien|0','mot|mien|0'),('tap|nhanh|20','mot|nhanh|20'),('tap|mien|0','mot|nhanh|20'),('tap|mien|0','mot|gan|0.3'),('tap|mien|0','mot|ngau|0.05')):
    print('C5',a,st(S,a),b,st(S,b),'Δphủ',ci(lambda x:st(x,a)[0]-st(x,b)[0]),'Δsai',ci(lambda x:st(x,a)[1]-st(x,b)[1]))
