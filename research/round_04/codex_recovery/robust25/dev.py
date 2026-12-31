from causes import cases,F,S,learn
from policy import plan,follow
import json
for mode in ('uniform','learned','guard'):
    for family in (F[:2],F):
        ok=harm=reads=0
        for p,b,u,r,h in cases():
            fits=learn(family,S,h)
            ws=[(f(1,v),(v,),i) for i,f in enumerate(family) for v in S if all(f(x,v)==y for x,y,_ in r)]
            tree=plan(ws,{w:1+int(family[w[2]] in fits) for w in ws},1,[0],mode)
            reads+=isinstance(tree,tuple)
            y=follow(tree,lambda q:u)
            t=json.loads(p.with_name(p.name.replace('always','twin')).read_text())[0]['y']
            ok+=y==t
            harm+=y!=None and y!=t==b['y']
        print(mode,len(family),ok,harm,reads)
