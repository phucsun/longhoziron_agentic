import json,random,sys,math,urllib.request,time
model,N,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; seed0=int(sys.argv[4]) if len(sys.argv)>4 else 0
C='ABCD'; HIT=.55; W=math.log(HIT/.15)
NAME=dict(A='cache layer',B='message queue',C='auth service',D='storage node')
PROBES=['latency trace','heap snapshot','packet capture','replay test','log diff','canary run','config audit','load test','checksum scan','thread dump']
def gen(p,opt,logp=False):
    d=dict(model=model,prompt=p,stream=False,think=False,options=dict(num_ctx=4096,**opt))
    if logp: d.update(logprobs=True,top_logprobs=20)
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=120))
        except Exception as e: err=e; time.sleep(1)
    raise err
def dist(ctx,suf):
    p=ctx+'\n\nNew evidence since then:\n'+('\n'.join(suf) if suf else '(none yet)')+'\n\nEach check is an independent, noisy indication (right about 55% of the time). Using ALL evidence, earlier and new, which single cause is most likely: A, B, C or D? Reply with one letter only.'
    L={c:1e-6 for c in C}
    for t in gen(p,dict(num_predict=1,temperature=0),True)['logprobs'][0]['top_logprobs']:
        k=t['token'].strip()
        if k in L: L[k]+=math.exp(t['logprob'])
    z=sum(L.values()); return {c:L[c]/z for c in C}
kl=lambda p,q:sum(p[c]*math.log(p[c]/q[c]) for c in C)
def line(r,i,c): return f'Check {i} ({r.choice(PROBES)}): result points to {c} ({NAME[c]}).'
def draw(r,t): return t if r.random()<HIT else r.choice([c for c in C if c!=t])
STY={'default':'Summarize the investigation so far for an agent that will continue it without seeing the log. Be concise (max 60 words).',
'progress':'Write a handoff note: current status, key findings, next step. Max 60 words.',
'conclude':'Compress the log into its main conclusion for the next agent. Max 30 words.',
'evidence':'Compress the log for the next agent, keeping what is needed to update beliefs later (which causes have support and how much). Max 60 words.'}
f=open(out,'a')
for s in range(seed0,seed0+N):
    r=random.Random(5000+s); wrong=s%2==1
    while True:
        t=r.choice(C); h=[draw(r,t) for _ in range(9)]; cnt={c:h.count(c) for c in C}; o=sorted(C,key=lambda c:-cnt[c])
        if cnt[o[0]]-cnt[o[1]] in(1,2) and (o[0]!=t)==wrong and cnt[t]>=1: break
    pre='You are diagnosing an outage. Possible causes: '+', '.join(f'{c} = {NAME[c]}' for c in C)+'.'
    H=pre+'\nInvestigation log:\n'+'\n'.join(line(r,i+1,c) for i,c in enumerate(h))
    z=sum(math.exp(W*cnt[c]) for c in C); post=[math.exp(W*cnt[c])/z for c in C]
    mk=lambda cs:[line(r,10+i,c) for i,c in enumerate(cs)]
    R=[mk([draw(r,t) for _ in range(4)])]
    O=[]
    for _ in range(3): u=r.choices(C,post)[0]; O.append(mk([draw(r,u) for _ in range(4)]))
    Q=[mk([c]*4) for c in C if c!=o[0]]
    F=[]; Fb=[]
    for _ in range(4):
        x=[draw(r,t) for _ in range(8)]; F.append(mk(x)); tot={c:cnt[c]+x.count(c) for c in C}; zz=sum(math.exp(W*tot[c]) for c in C); Fb.append(math.exp(W*tot[t])/zz)
    full={k:[dist(H,x) for x in v] for k,v in dict(R=R,O=O,C=Q,F=F).items()}
    for sty,p in STY.items():
      for rep in range(2):
        m=gen(H+'\n\n'+p,dict(num_predict=110,temperature=.8,seed=s*10+rep))['response'].strip()
        M=pre+'\nHandoff summary of 9 earlier checks:\n'+m
        d={k:[dist(M,x) for x in v] for k,v in dict(R=R,O=O,C=Q,F=F).items()}
        f.write(json.dumps(dict(s=s,wrong=wrong,style=sty,rep=rep,summ=m,cnt=cnt,truth=t,lead=o[0],bayes=sum(Fb)/4,
          now=kl(dist(H,[]),dist(M,[])),**{'d'+k:sum(kl(a,b) for a,b in zip(full[k],d[k]))/len(d[k]) for k in 'ROCF'},
          full_ok=sum(x[t] for x in full['F'])/4,ok=sum(x[t] for x in d['F'])/4))+'\n'); f.flush()
