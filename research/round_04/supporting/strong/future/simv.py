import random,itertools
def run(m,n,irr,noise,T=400,seed=0):
    r=random.Random(f'{seed}{m}{n}{irr}{noise}');A={k:0 for k in('RATIO','GREEDY','ALL','NONE','PMAX')};O=0
    for _ in range(T):
        c=[r.choice([1,2,3])*(r.choice([1,1,1,15]) if irr else 1) for _ in range(n)];dep=[{i for i in range(m) if r.random()<.25} for _ in range(n)]
        for j in range(1,n):
            for k in r.sample(range(j),min(j,r.choice([1,1,2]))):dep[j]=dep[j]|dep[k]
        p=[r.choice([.02,.1,.3,.5]) for _ in range(m)];v=[r.choice([.3,1,3]) for _ in range(m)]
        def cost(S,q):
            t=sum(v[i] for i in S)
            for j in range(n):
                a=1.
                for i in dep[j]:
                    if i not in S:a*=1-q[i]
                t+=c[j]*(1-a)
            return t
        q=[min(.95,max(.005,x*r.choice([1/noise,1,noise]))) for x in p] if noise>1 else p
        O+=min(cost(set(S),p) for k in range(m+1) for S in itertools.combinations(range(m),k))
        D=[sum(c[j] for j in range(n) if i in dep[j]) for i in range(m)];S={i for i in range(m) if v[i]<q[i]*D[i]};A['RATIO']+=cost(S,p)
        S=set()
        while 1:
            b=min(((cost(S^{i},q),i) for i in range(m)));
            if b[0]>=cost(S,q)-1e-9:break
            S=S^{b[1]}
        A['GREEDY']+=cost(S,p);A['ALL']+=cost(set(range(m)),p);A['NONE']+=cost(set(),p);A['PMAX']+=cost({i for i in range(m) if q[i]>=.3},p)
    print(f'{m} tiền đề, {n} bước, không đảo ngược={irr}, nhiễu p x{noise}: OPT {O/T:.1f} |',' '.join(f'{k} +{100*(x/O-1):.0f}%' for k,x in A.items()))
for m,n in((6,8),(9,14)):
    for irr in(0,1):
        for z in(1,3):run(m,n,irr,z)
