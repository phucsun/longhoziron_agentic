import json,sys,random
L=[json.loads(l) for l in open(sys.argv[1])];R=random.Random(0);K=[k for k in L[0] if '|' in k]
ok={k:[int(r[k][1].lower()==r[k.split('|')[0]]['a'].lower()) for r in L] for k in K}
print('n',len(L))
for k in K: print(f'{k:20s} acc {sum(ok[k])/len(L):.3f}  đáp án trong memory {sum(r[k.split("|")[0]]["a"] in r[k][0] for r in L)/len(L):.3f}  ký tự {sum(r[k][2] for r in L)/len(L):.0f}')
def ci(x,y):
    v=[p-q for p,q in zip(ok[x],ok[y])];b=sorted(sum(R.choices(v,k=len(v)))/len(v) for _ in range(4000));return '%+.3f [%+.3f, %+.3f]'%(sum(v)/len(v),b[100],b[3899])
for m in ('reverse','random','late'):
    for o in ('none','blind','llm'): print(m,'plan −',o,ci(f'{m}|45|plan',f'{m}|45|{o}'))
