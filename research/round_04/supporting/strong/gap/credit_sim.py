import random,itertools,math
def sim(p,a,d,n=1500,W=6,seed=1):
    r=random.Random(seed);S=dict(sig=0,shsig=0,use=0,tp=0,pos=0,sh=0,trung=0,thieu=0,noi=0)
    for _ in range(n):
        M=[r.sample(range(8),8) for _ in range(3)];x=r.randrange(8);g=[];u=x
        for j in range(3):g.append((j,u,M[j][u]));u=M[j][u]
        T=[]   # (worker, j, u, v, tên lệch?)
        for j in range(3):
            for s in range(8):
                w=r.randrange(W);ws=[w]
                if (j,s,M[j][s]) in g and r.random()<d:ws.append((w+r.randrange(1,W))%W)
                for k in ws:
                    if r.random()>=p:T.append((k,j,s,M[j][s],r.random()<a))
        G=[[t for t in T if t[1:4]==e] for e in g]
        def R(K):return int(all(any(t[0] in K and not t[4] for t in E) for E in G))   # một-một: đường duy nhất, đúng khi đủ ba cạnh khớp
        A=frozenset(range(W));v={frozenset(c):0 for k in range(W+1) for c in itertools.combinations(range(W),k)}
        for K in v:v[K]=R(K)
        full=v[A];S['sig']+=0<sum(full-v[A-{i}] for i in A);S['shsig']+=full
        for i in A:
            use=any(t[0]==i for E in G for t in E);l=full-v[A-{i}];sh=sum(math.factorial(len(K))*math.factorial(W-len(K)-1)/math.factorial(W)*(v[K|{i}]-v[K]) for K in v if i not in K);S['use']+=use;S['pos']+=l>0;S['tp']+=use and l>0;S['sh']+=use and sh>0
            if use and l<=0:
                if full:S['trung']+=1
                elif any(not E for E in G):S['thieu']+=1
                else:S['noi']+=1
    u=S['use'];return f"p={p} a={a} d={d} | câu có tín hiệu LOO {S['sig']/n:.2f} Shapley {S['shsig']/n:.2f} | độ nhạy LOO {S['tp']/u:.2f} Shapley {S['sh']/u:.2f} | chính xác LOO {S['tp']/max(1,S['pos']):.2f} | LOO=0 oan: trùng {S['trung']/u:.2f} cạnh khác thiếu {S['thieu']/u:.2f} phép nối {S['noi']/u:.2f}"
for z in [(0,0,0),(0,0,.5),(.25,0,0),(0,.27,0),(.25,.27,0),(.25,.27,.5),(.05,.05,.5)]:print(sim(*z))
