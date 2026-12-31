"""CPU: như norag.py nhưng độn kho lên 800 đoạn bằng đoạn của data_2wiki_800 (câu khác). Truy vấn vẫn từ trace 14K."""
import sys;sys.argv=['x','e2']
from p7_supp import *
R8=json.load(open('data_2wiki_800.json'));rng=random.Random(1)
def run(pad):
    out={(m,k):[0,0,0,0] for m in('goc','truyvan') for k in(1,3,5,10,20)};n=G=BR=0
    for x,d in zip(Q,D):
        ps=list(dict.fromkeys(x['ps']))
        if pad:
            r=rng.choice(R8);Z=[p.strip() for p in re.split(r'(?:^|\n)Document \d+:\n',r['context']) if p.strip()];have={p.split('\n')[0] for p in ps};Z=[p for p in Z if p.split('\n')[0] not in have];ps=ps+Z[:800-len(ps)]
        rng.shuffle(ps);T=[Counter(norm(p).split()) for p in ps];n+=1;G+=len(x['gp']);BR+=len(x['br'])
        rank=lambda q:[ps[i] for s,i in sorted(((s,i) for i,s in enumerate(bm(q,T))),key=lambda z:(-z[0],z[1])) if s>0]
        g0=rank(d[1]);RS=[rank(z['q']) for z in d[3]]
        for (m,k),o in out.items():
            seen=set();tk=0
            for O in ([g0] if m=='goc' else RS): A=[p for p in O if p not in seen][:k];seen|=set(A);tk+=sum(len(p)/3.75 for p in A)
            g=len(seen&x['gp']);o[0]+=g;o[1]+=len(seen&x['br']);o[2]+=g==len(x['gp']);o[3]+=tk
    for (m,k),o in out.items(): print('800 đoạn' if pad else '14K',m,f'k={k}: đoạn vàng {100*o[0]/G:.0f}% bắc cầu {100*o[1]/BR:.0f}% đủ câu {o[2]}/{n} token/câu {o[3]/n:.0f}')
run(True)
