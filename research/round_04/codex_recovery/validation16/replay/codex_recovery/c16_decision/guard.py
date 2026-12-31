"""Sensitivity to schedule shift. Query plans fixed. Robust to any subset of reconciliations."""
import json
from decision import *
def deadline(T,I,v):
    if not I:raise ValueError('no supported writer')
    p={};c=True
    for j,b in enumerate(v):
        a={T[i][j] for i in I}
        if len(a)>1:c=False
        elif b not in a:p[j]=next(iter(a))
    return p,c
def main():
 for group in ('dev','fresh'):
    for m in ('decision2','model2','random2','none0'):
        total=acc=cert=correct=writes=0
        for x in map(json.loads,open('evidence.jsonl')):
            if x['split']!=group:continue
            H,T,N,leaf,parts,_=build(x['root'],x['v'],x['u'],x['archive'])
            I=tuple(range(len(H)))
            for q in x['arms'][m]['asked']:I=parts(I,q)[x['answers'][q]]
            p,c=deadline(T,I,x['v'])
            total+=1;cert+=c;writes+=len(p)
            acc+=list(end(x['hidden'],x['u'],x['v'],p))==x['truth']
            ok=all(p.get(j,b)==x['truth'][j] for j,b in enumerate(x['v']))
            correct+=ok
            if c:assert ok
        print(group,m,total,acc,cert,correct,writes)
if __name__=='__main__':main()
