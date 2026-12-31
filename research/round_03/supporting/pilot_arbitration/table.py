import json,math,sys,urllib.request,random,os
from env import *
model=sys.argv[1]; out=sys.argv[2]
BASE='- Search containers to find the mug.\n- Take the mug when you see it.\n- Put the mug on the table to finish.'
ED={'base':BASE,
'noop_polite':BASE+'\n- Be polite and keep a professional attitude.',
'noop_focus':BASE+'\n- Stay focused on the goal at every step.',
'wash':BASE+'\n- The mug must be washed at the sink before it is put on the table.',
'norevisit':BASE+'\n- Never go back to a container you have already opened.',
'openhere':BASE+'\n- When you stand at an unopened container, open it right away.',
'rush':BASE+'\n- After taking the mug, go straight to the table and finish.',
'recheck':BASE+'\n- Before opening a new container, go back and double-check the ones already opened.',
'fridge':BASE+'\n- Mugs are usually in the fridge, so check it first.',
'rewrite':'- Look inside containers until the mug is located.\n- Pick the mug up once it is visible.\n- Finish by placing the mug on the table.'}
S=set().union(*[reach(h) for h in BOX]); S=sorted(S,key=lambda s:(s[0],sorted(s[1]),s[2])); print(len(S),'states')
done=set()
if os.path.exists(out): done={(json.loads(l)['e'],json.loads(l)['s']) for l in open(out)}
def ask(sk,s):
    A=acts(s); r=random.Random(text(s)); r.shuffle(A)       # fixed order per state, shared by all skills
    L='ABCDEFGHIJ'[:len(A)]
    p=f'Task: put a clean mug on the table.\nSkill notes:\n{sk}\n\nState: {text(s)}\nActions:\n'+'\n'.join(f'{l}. {atext(a)}' for l,a in zip(L,A))+'\n\nReply with the letter of the best next action only.'
    d=dict(model=model,prompt=p,stream=False,think=False,logprobs=True,top_logprobs=20,options=dict(num_predict=1,temperature=0,num_ctx=2048))
    t=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=120))['logprobs'][0]['top_logprobs']
    q={l:1e-5 for l in L}
    for x in t:
        k=x['token'].strip()
        if k in q: q[k]+=math.exp(x['logprob'])
    z=sum(q.values()); return {atext(a):q[l]/z for l,a in zip(L,A)}
f=open(out,'a')
for s in S:
    for e,sk in ED.items():
        if (e,repr((s[0],sorted(s[1]),s[2]))) in done: continue
        f.write(json.dumps(dict(e=e,s=repr((s[0],sorted(s[1]),s[2])),p=ask(sk,s)))+'\n')
    f.flush()
