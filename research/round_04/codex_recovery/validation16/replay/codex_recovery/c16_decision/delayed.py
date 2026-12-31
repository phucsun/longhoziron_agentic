# Two possible futures of a controller after its latency changes.
import json
from decision import *
for group in ('fresh','dev'):
 n=wrong=unnecessary=0
 for x in map(json.loads,open('evidence.jsonl')):
    if x['split']!=group:continue
    H,T,N,leaf,parts,_=build(x['root'],x['v'],x['u'],x['archive'])
    I=tuple(range(len(H)))
    for q in x['arms']['decision2']['asked']:I=parts(I,q)[x['answers'][q]]
    p,risk=leaf(I)
    if risk[0]:continue
    n+=1
    for j,(k,d) in enumerate(x['hidden']):
        if d<=2 and j+1 in p:unnecessary+=1
    # All writers delayed past the recovery deadline. Archive timings did not shift.
    wrong+=any(p.get(j,v)!=x['truth'][j] for j,v in enumerate(x['v']))
 print(group,n,wrong,unnecessary)
