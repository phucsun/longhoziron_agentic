# Does within-task contrast yield an identified scope? Fictional tools, hidden moderator, open models via local Ollama.
import json,random,sys,urllib.request,itertools,time,re
model,N,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]
ATT={'dock':['east','west'],'seal':['wax','foil'],'shift':['day','night'],'grade':['bulk','fine'],'origin':['harbor','inland']}
def ask(p,schema,seed,n):
    b=json.dumps(dict(model=model,prompt=p,stream=False,think=False,format=schema,options=dict(temperature=0,seed=seed,num_predict=n,num_ctx=8192))).encode()
    r=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b,{'Content-Type':'application/json'}),timeout=180))
    return json.loads(r['response'])
S1={'type':'object','properties':{'when_to_use':{'type':'string'},'procedure':{'type':'string'},'scope_attributes':{'type':'array','items':{'type':'string','enum':list(ATT)+['none']}},'evidence_sufficient_for_scope':{'type':'boolean'}},'required':['when_to_use','procedure','scope_attributes','evidence_sufficient_for_scope']}
def desc(c): return ', '.join(f'{k}={v}' for k,v in c.items())
def trace(c,a,ok,i): return f'Run {i}: shipment [{desc(c)}]. Agent: inspect(shipment) -> ok. Agent: {a}(shipment) -> accepted. Agent: close(shipment). Final result: {"SUCCESS" if ok else "FAILURE"}.'
f=open(out,'a')
for s in range(N):
    rng=random.Random(1000+s); keys=list(ATT); mod=rng.choice(keys); src={k:rng.choice(v) for k,v in ATT.items()}
    A,B=rng.sample(['tamp','braze','flume','quill','sorrel','girdle'],2)
    right=lambda c:A if c[mod]==src[mod] else B
    flip=lambda c,k:{**c,k:[x for x in ATT[k] if x!=c[k]][0]}
    pair=lambda c:[(c,A,right(c)==A),(c,B,right(c)==B)]
    others=[dict(zip(keys,v)) for v in itertools.product(*ATT.values())]; rng.shuffle(others)
    # equal budget (12 runs) for within12, near-miss, random-context arms; within4 shows effect of more same-task runs
    arms={'within4':pair(src)*2,'within12':pair(src)*6,'nearmiss12':pair(src)*1+sum([pair(flip(src,k)) for k in keys],[]),
          'random12':pair(src)+sum([pair(c) for c in [o for o in others if o!=src][:5]],[])}
    T=[flip(src,mod),flip(flip(src,mod),rng.choice([k for k in keys if k!=mod]))]+[flip(src,k) for k in rng.sample([k for k in keys if k!=mod],2)]
    for _ in range(2):
        c=rng.choice(others); T.append(c)
    for arm,runs in arms.items():
        runs=runs[:]; rng2=random.Random(s); rng2.shuffle(runs)
        p='You write reusable skills for a warehouse agent from past runs. The tools are proprietary, so rely only on the evidence.\n'+'\n'.join(trace(c,a,o,i+1) for i,(c,a,o) in enumerate(runs))+f'\n\nWrite one skill saying which of {A} or {B} to call before closing, and exactly when. In scope_attributes list the shipment attributes that decide when it applies (or "none" if it applies to every shipment). Set evidence_sufficient_for_scope to true only if the runs actually show which attributes matter.'
        try:
            t0=time.time(); k=ask(p,S1,s,400)
            S2={'type':'object','properties':{f'c{i}':{'type':'string','enum':[A,B,'UNKNOWN']} for i in range(len(T))},'required':[f'c{i}' for i in range(len(T))]}
            q=f'Skill.\nWhen to use: {k["when_to_use"]}\nProcedure: {k["procedure"]}\n\nThe available packing tools are {A} and {B}; exactly one is correct for each shipment. Using the skill, choose the tool for each shipment, or UNKNOWN if the skill does not determine it.\n'+'\n'.join(f'c{i}: {desc(c)}' for i,c in enumerate(T))
            a=ask(q,S2,s,150)
        except Exception as e: print('ERR',s,arm,repr(e)[:100],flush=True); continue
        f.write(json.dumps(dict(model=model,s=s,arm=arm,mod=mod,skill=k,A=A,B=B,ans=[a[f'c{i}'] for i in range(len(T))],gold=[right(c) for c in T],t=round(time.time()-t0,1)))+'\n'); f.flush()
