"""Exploratory, truth exposed only for controlled contrasts and diagnosis."""
from common import *
import ast
def variants(src):
    tree=ast.parse(src)
    for j,node in enumerate(ast.walk(tree)):
        if not isinstance(node,ast.Constant) or type(node.value)!=int:continue
        k=node.value
        if k<=1:continue
        for v in range(1,101):
            if v==k:continue
            node.value=v
            yield (node.lineno,k,v),model(ast.unparse(tree))
        node.value=k

def scan(s):
    src=source(s);h=model(src);t=I.M.rules(s)[0]
    source_cases=list(obs(I.ca(s,'sau')))
    cases=[list(obs(world(s,j))) for j in range(30000,30020)]
    def equal(m,r):
        x,e,y=r
        try:return sorted(call(m,x,e))==y
        except (KeyError,IndexError,TypeError,ZeroDivisionError):return False
    bad=[[r for r in a if not equal(h,r)] for a in cases]
    possible={}
    for key,m in variants(src):
        idx=[i for i,b in enumerate(bad) if b and i not in possible and all(equal(m,r) for r in b)]
        if idx and all(equal(m,r) for r in source_cases):
            for i in idx:
                if all(equal(m,r) for r in cases[i]):possible[i]=key
    missed={};spurious={};novel=C();num=C()
    def status(y):return next((v for _,_,f,v in y if f=='status'),None)
    for i,bb in enumerate(bad):
        for x,e,y in bb:
            k=e['writer']
            if k=='shop':
                q=e['input']['qty']
                old=[z['input']['qty'] for _,z,_ in source_cases if z['writer']==k]
                if q not in old:num[i]+=1
                if status(y) not in {status(z) for _,a,z in source_cases if a['writer']==k}:novel[i]+=1
            p=sorted(call(h,x,e))
            # Replace by observed values from the source domain; one coordinate per probe.
            for table in ('item','cat'):
                for rid,row in x[table].items():
                    for field,v in row.items():
                        if type(v)!=int:continue
                        alt=source_cases[0][0][table][rid][field]
                        if alt==v:continue
                        z={**x,table:{**x[table],rid:{**row,field:alt}}}
                        a=sorted(call(t,z,e))!=y
                        b=sorted(call(h,z,e))!=p
                        if a!=b:
                            d=missed if a else spurious
                            d.setdefault(i,(k,table,rid,field,v,alt,e['id']))
                            break
                    if i in missed and i in spurious:break
                if i in missed and i in spurious:break
    return dict(seed=s,constant=possible,missed=missed,spurious=spurious,novel=novel,qty=num)
if __name__=='__main__':
    for s in range(1300,1312):print(json.dumps(scan(s)),flush=True)
