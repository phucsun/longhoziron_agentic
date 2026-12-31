from pathlib import Path
import json,collections
import generate
# Instrument the frozen local simulator for scoring only.
src=Path(generate.__file__).read_text()
assert src.count('Y,t,after')==1
E={}
exec(src.replace('Y,t,after','Y,t,after,params'),E)
def effect(s,p,pre,wrong,extra):
 def roll(a):
    path=[]
    for (axes,labels),values in zip(s,p):
        row=(a,*path,*extra)
        path.append(values[labels[tuple(row[j] for j in axes)]])
    return path
 v,t=roll(wrong),roll(pre)
 return tuple((j,b) for j,(a,b) in enumerate(zip(v,t)) if a!=b)
D=list(map(json.loads,open('relevance.jsonl')))
C=collections.Counter()
for x in D:
 full=E['create'](x['i'],6)
 assert full[:-1]==generate.create(x['i'],6)
 _,d,a,e,q,v,y,t,s,p=full
 base=effect(s,p,a,d[0][0][0][0],e)
 assert base==tuple((j,b) for j,b in enumerate(t) if v[j]!=b)
 changed=any(effect(s,p,a,d[0][0][0][0],tuple(b if j==x['k'] else f for j,f in enumerate(e)))!=base for b in range(3))
 assert not x['must'] or changed
 assert x['maybe'] or not changed
 C[x['structural'],x['maybe'],x['must'],changed]+=1
print(C)
for regime in ['normal','drift','hidden']:
 A=[x for x in map(json.loads,open('fresh.jsonl')) if x['regime']==regime]
 print(regime,'union cert by empty support',collections.Counter((x['R']['all']['options']==0,x['R']['union']['cert']) for x in A))
