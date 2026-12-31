"""Số đoạn cạnh tranh và truy hồi có gắn biến khi kho lớn dần (gộp ngữ cảnh các câu diag khác vào). BM25, không gọi model. Đếm theo từ khoá quan hệ: chỉ là đại diện thô."""
import sys,json,re,random;sys.path[:0]=['../actions','../verify'];import loop as L
from run import norm
from collections import Counter
import math
D=json.load(open('../parser_pilot/data/musique16k_diag.json'));IX=[L.IX(r['context']) for r in D]
STOP=set('the a an of in on to is was were what which who whom where when did does do for by from that it its has have had and or how many much with name located'.split())
class BM:
    def __init__(s,T):
        s.T=[norm(t).split() for t in T];s.tf=[Counter(t) for t in s.T];s.av=sum(map(len,s.T))/len(T);df=Counter(w for t in s.tf for w in t);n=len(T);s.idf={w:math.log(1+(n-d+.5)/(d+.5)) for w,d in df.items()};s.inv={}
        for i,t in enumerate(s.tf):
            for w in t:s.inv.setdefault(w,[]).append(i)
    def rank(s,q,j):
        c=Counter()
        for w in set(norm(q).split()):
            for i in s.inv.get(w,[]):f=s.tf[i][w];c[i]+=s.idf[w]*f*2.2/(f+1.2*(.25+.75*len(s.T[i])/s.av))
        x=c[j];return 1+sum(v>x for v in c.values()) if x else 10**6
R=random.Random(3);Q=R.sample(range(100),50)
for size in(1,8,30,100):
    n_=[];a=[];b=[];g=[]
    for i in Q:
        r=D[i];oth=R.sample([x for x in range(100) if x!=i],size-1);T=list(IX[i].P)+[p for x in oth for p in IX[x].P];T=list(dict.fromkeys(T))
        bm=BM(T);ix=IX[i];num=[int(re.match(r'Paragraph (\d+):',z)[1]) for _,z in ix.fl]
        for h in r['hops']:
            if '#' not in h['q']:continue
            w=[x for x in norm(re.sub(r'#\d+','',h['q'])).split() if x not in STOP]
            if not w:continue
            j=T.index(ix.P[num.index(int(h['doc']))]);sub=re.sub(r'#(\d+)',lambda m:r['hops'][int(m[1])-1]['a'],h['q'])
            n_.append(sum(all(any(y.startswith(x[:5]) for y in t) for x in w) for t in bm.tf) if size<100 or len(n_)<40 else n_[-1]);a.append(bm.rank(' '.join(w),j));b.append(bm.rank(sub,j));g.append(bm.rank(r['input']+' '+sub,j))
    q=lambda x:[sorted(x)[int(p*(len(x)-1))] for p in(.5,.75,.9)];t=lambda x,k:round(100*sum(v<=k for v in x)/len(x))
    print(f'kho {len(T)} đoạn | chặng {len(b)} | đoạn cùng từ quan hệ p50-75-90 {q(n_)} | biết chủ thể: top5 {t(b,5)}% top20 {t(b,20)}% | ghép câu gốc: top5 {t(g,5)}% | chỉ quan hệ: top5 {t(a,5)}% top50 {t(a,50)}%',flush=True)
