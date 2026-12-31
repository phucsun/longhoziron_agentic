import sys,json,time
from concurrent.futures import ThreadPoolExecutor
from lib import *
G=4;N=6;K=3; order=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); out=open(f'{order}.jsonl','a'); ex=ThreadPoolExecutor(2)
def write(q,m,c,seed): return call(mem_prompt(q,m,c,'slot'),36,1.0,seed)['response'].strip()
def prob(q,y,body):
    r=call(chat(f'{body}\nQuestion: {q}{' First identify the founder, then the spouse, then the city.' if 'spouse' in q else ' First identify the founder, then the city.'}\nAnswer with the city name only.'),1,0).get('logprobs')
    if not r: return 1e-4
    return max(1e-4,sum(math.exp(x['logprob']) for x in r[0]['top_logprobs'] if x['token'].strip() and y.startswith(x['token'].strip()) and not any(z!=y and z.startswith(x['token'].strip()) for z in C)))
def body(m,ch,t): # raw remaining parts (latest first), then memory last
    return ''.join(f'Part: {c}\n' for i,c in reversed(list(enumerate(ch))) if i>=t)+'Notes from earlier parts: '+(m or '(empty)')
def roll(x,m,t,seed):
    for k in range(t,K): m=write(x['q'],m,x['chunks'][k],seed*10+k)
    return prob(x['q'],x['a'],body(m,x['chunks'],K))
for s in range(a,b):
    t0=time.time(); x=inst(s,K)
    if order=='two':
        import re; f=re.search(r'founder of (\w+)',x['q'])[1]; b=re.search(f+r' was founded by (\w+)',' '.join(x['chunks']))[1]; r0=random.Random(s+7)
        x['chunks'][0]+=f' {b} was born in {r0.choice([c for c in C if c not in x["chunks"][0]])}.'; x['a']=re.search(b+r' was born in (\w+)',x['chunks'][0])[1]; x['q']=f'In which city was the founder of {f} born?'
    ch=x['chunks'];q=x['q'];y=x['a']
    def full(g):
        M=['']
        for k in range(K): M.append(write(q,M[-1],ch[k],1000*s+100*g+k))
        return M
    Ms=list(ex.map(full,range(G)))
    jobs={}
    for g,M in enumerate(Ms):
        for t in range(1,K):
            for i in range(N): jobs[('V',g,t,i)]=ex.submit(roll,x,M[t],t,90000+s*1009+g*211+t*53+i)
        for t in range(K+1):
            jobs[('phi',g,t)]=ex.submit(prob,q,y,body(M[t],ch,t))
            jobs[('myo',g,t)]=ex.submit(prob,q,y,body(M[t],ch,K))
            if t: jobs[('hnew',g,t)]=ex.submit(prob,q,y,body(M[t],[ch[t-1]],0)); jobs[('hold',g,t)]=ex.submit(prob,q,y,body(M[t-1],[ch[t-1]],0))
            if t:
                for j in range(t+1,K+1): jobs[('pn',g,t,j)]=ex.submit(prob,q,y,body(M[t],[ch[j-1]],0)); jobs[('po',g,t,j)]=ex.submit(prob,q,y,body(M[t-1],[ch[j-1]],0))
    r={'|'.join(map(str,k)):v.result() for k,v in jobs.items()}
    out.write(json.dumps(dict(seed=s,x=x,M=Ms,r=r))+'\n'); out.flush(); print(order,s,round(time.time()-t0),'s phi0 %.2f'%r['phi|0|0'],'final',[round(r[f'phi|{g}|{K}'],2) for g in range(G)],flush=True)
