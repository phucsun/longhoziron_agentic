import sys,time,numpy as np
from lib import *
G=6; out=open('ess.jsonl','a')
def gen(p,seed):
    r=call(p,60,1.0,seed); return r['response'],[(x['token'],x['logprob']) for x in r['logprobs'] if x['token']!='<|im_end|>']
def score(p,toks):          # token by token: returns (upper, lower) log-likelihood
    u=l=0; s=p
    for t,_ in toks:
        T=None
        for z in range(25):      # EOS-first gives no logprobs: resample a non-EOS token (distribution reported is the same)
            r=call(s,1,0 if z==0 else 1.0,z).get('logprobs')
            if r: T={x['token']:x['logprob'] for x in r[0]['top_logprobs']}; break
        if T is None: u+=-3; l+=-20; s+=t; continue   # P(non-EOS)<~0.1: rough upper bound
        if t in T: u+=T[t]; l+=T[t]
        else: u+=min(T.values()); l+=-20
        s+=t
    return u,l
for fmt in ['slot','free']:
  for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    x=inst(seed); M=['']*G; k=0
    M=[gen(mem_prompt(x['q'],'',x['chunks'][0],fmt),100*seed+g)[0].strip() for g in range(G)]
    new=[gen(mem_prompt(x['q'],M[g],x['chunks'][1],fmt),100*seed+50+g) for g in range(G)]
    U=np.zeros((G,G));L=np.zeros((G,G)); t0=time.time()
    for i in range(G):
        for j in range(G): U[i,j],L[i,j]=score(mem_prompt(x['q'],M[i],x['chunks'][1],fmt),new[j][1])
    own=[sum(p for _,p in new[j][1]) for j in range(G)]
    out.write(json.dumps(dict(fmt=fmt,seed=seed,M=M,new=[n[0] for n in new],U=U.tolist(),L=L.tolist(),own=own))+'\n'); out.flush()
    print(fmt,seed,round(time.time()-t0),'s','check',np.round(np.diag(U)-own,2),flush=True)
