import json,sys,random
L=[json.loads(l) for l in open(sys.argv[1])]; R=random.Random(0)
K=[k for k in L[0] if '|' in k]; ok={k:[int(r['a'].lower() in r[k][1].lower()) for r in L] for k in K}
print('n',len(L))
for k in K: print(f'{k:28s} acc {sum(ok[k])/len(L):.3f}  answer in memory {sum(r["a"] in r[k][0] for r in L)/len(L):.3f}  chars {sum(len(r[k][0]) for r in L)/len(L):.0f}')
def ci(v):
    b=sorted(sum(R.choices(v,k=len(v)))/len(v) for _ in range(4000)); return '%+.3f [%+.3f, %+.3f]'%(sum(v)/len(v),b[100],b[3899])
d=lambda x,y:[p-q for p,q in zip(ok[x],ok[y])]
for o in ('linkable','unlinkable'):
    for B in (120,180,400): print(o,B,'contract-nocontract',ci(d(f'{o}|{B}|contract',f'{o}|{B}|nocontract')))
    for n in ('nocontract_fifo','rewrite','mergeprompt','mhm'): print(o,180,'contract-'+n,ci(d(f'{o}|180|contract',f'{o}|180|{n}')))
print('diff-in-diff 180',ci([p-q for p,q in zip(d('linkable|180|contract','linkable|180|nocontract'),d('unlinkable|180|contract','unlinkable|180|nocontract'))]))
