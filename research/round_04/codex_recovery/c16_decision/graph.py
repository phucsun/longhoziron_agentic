"""Finite common-parameter graphs in topological order. Writers indexed by a shared world."""
from itertools import product
def step(h,nodes,root,initial=None,patch=None):
 y=[root]
 for i,(parents,f,active) in enumerate(nodes,1):
    if initial is None or active(h):
        y.append(f(h,*(y[k] for k in parents)))
    else:y.append(patch.get(i,initial[i]))
 return tuple(y)
def solve(nodes,H,root,live):
 if not H:raise ValueError('inconsistent')
 T={h:step(h,nodes,root) for h in H}
 def err(h,p):return {i for i,(a,b) in enumerate(zip(step(h,nodes,root,live,p),T[h])) if a!=b}
 ref={h:err(h,{}) for h in H}
 options=[]
 for i,(_,_,active) in enumerate(nodes,1):
    vals={T[h][i] for h in H if not active(h)}
    options.append([None]+[a for a in sorted(vals) if a!=live[i]])
 best=None
 for a in product(*options):
    p={i:v for i,v in enumerate(a,1) if v is not None}
    E={h:err(h,p) for h in H}
    if not all(E[h]<=ref[h] for h in H):continue
    key=(max(map(len,E.values())),sum(map(len,E.values())),len(p))
    if best is None or key<best[0]:best=key,p
 return best,T
if __name__=='__main__':
 # shared latent bit: factual A=1 => B=C=1, D=1. A=0 => B=C=h, D=0.
 off=lambda h:False
 on=lambda h:True
 f=lambda h,x:x|h
 nodes=[((0,),f,on),((0,),f,on),((0,1,2),lambda h,a,b,c:a|(b^c),off)]
 best,T=solve(nodes,(0,1),0,[1]*4)
 assert best==((0,0,1),{3:0})
 assert {b^c for b,c in product((0,1),repeat=2)}=={0,1}
 print('shared',best,T)
 # active merge cancellation. C is certainly 0 but fixing it alone breaks XOR in h=0.
 nodes=[((0,),f,off),((0,),lambda h,x:x,off),((1,2),lambda h,b,c:b^c,on)]
 best,T=solve(nodes,(0,1),0,[1,1,1,0])
 assert step(0,nodes,0,[1,1,1,0],{2:0})[-1]!=T[0][-1]
 assert best[1]=={}
 print('merge',best,T)
