import sys,collections,json,an25 as A
S=sys.argv[1];N='∅';C=collections.Counter();ex=[]
for w in('e15','e17'):
  for i in range(4):
    Q={(d['seed'],d['v'],):d for d in A.load(f'{S}/z_{w}_{i}.pkl')}
    for d in A.load(f'{S}/w_{w}_{i}.pkl'):
        z=Q[d['seed'],d['v']];cp={tuple(a):tuple(b) for a,b in d['r']['comp']};com=lambda k:cp.get(k,k);cur,rt=d['cur'],d['rt'];Y=[{**cur,**{tuple(x[:3]):x[3] for x in y}} for y in d['r']['Y']];KS=set(cur)|set(rt)
        for y in Y:KS|=set(y)
        G=collections.defaultdict(list)
        for k in KS:G[com(k)].append(k)
        pk={tuple(g):{tuple(x[:3]):x[3] for x in ch} for g,_,ch in d['r']['pick']};L=z['r']['f5b'][0][2]
        for g,ks in G.items():
            Z={json.dumps([y.get(k,N) for k in ks]) for y in Y};t=json.dumps([rt.get(k,N) for k in ks]);f=json.dumps([pk.get(g,{}).get(k,cur.get(k,N)) for k in ks])
            if len(Z)==1 and '22a4' not in str(Z) and Z!={f}:
                r=[l for l in L if any(com(tuple(c))==g for c in l[4])];q=[l for l in r if l[2]!='lan'];gain=sum(cur.get(k,N)!=rt.get(k,N) for k in ks)
                key=(q[0][1],q[0][2],json.dumps(q[0][3])[:40]) if q else ('lan',) if r else ('khong ly do',);C[key]+=gain;ex.append((d['seed'],d['v'],g,q[:1] or r[:1],d['r']['nh']))
for k,v in C.most_common(25):print(k,v)
for x in ex[:6]:print(x)
