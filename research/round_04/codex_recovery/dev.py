from pathlib import Path
import sys,os,json,ast,builtins,re
from itertools import combinations
from replay import Graph,check,loss,plans
G=Path(__file__).resolve().parents[1]/'supporting/stratus/ghep'
sys.path.insert(0,str(G))
if not __debug__: raise RuntimeError('Verification needs assertions enabled')
if os.getenv('EXEC27'): raise RuntimeError('DEV only')
import it_ct as I

def model(src):
    # Restricted to the audited DEV corpus; not a sandbox for arbitrary programs.
    tree=ast.parse(src)
    allowed='Mult Sub Continue IfExp BoolOp NotIn Dict Div arguments BinOp Subscript comprehension Load GtE In Expr arg Tuple USub keyword Mod FloorDiv FunctionDef Gt LtE Return Call Constant Eq Store Or ExceptHandler Not For List ListComp Try Add Lambda Break NotEq If AugAssign Assign And Compare GeneratorExp Attribute Lt IsNot Is Name Module While Slice UnaryOp'.split()
    for n in ast.walk(tree):
        if type(n).__name__ not in allowed: raise ValueError(type(n))
        if isinstance(n,ast.Attribute) and n.attr not in 'get values isdigit add items sort append keys split'.split(): raise ValueError(n.attr)
        if isinstance(n,ast.Name) and '__' in n.id: raise ValueError(n.id)
    env={'__builtins__':{k:getattr(builtins,k) for k in 'any isinstance range sum int set abs sorted max min round str float list dict tuple Exception KeyError ValueError'.split()}}
    exec(compile(tree,'dev','exec'),env)
    return env

def load():
    z={(x['seed'],x['k']):x for x in map(json.loads,(G/'it_ct_dev.jsonl').read_text().splitlines()) if x['cd']=='sau'}
    a={(x['seed'],x['nh']):x for x in map(json.loads,(G/'doi_dev.jsonl').read_text().splitlines()) if x['cd']=='sau' and x['nh'] in ('IND3','DIV','TGTA')}
    for s in range(1300,1312):
        w=I.ca(s,'sau')
        def unpack(x,c):
            h=model(c)
            assert check(h,w['s0'],w['E'])==w['st']
            return h,x['r']
        base=[unpack(z[s,k],I.M.Y.code(z[s,k])) for k in range(3) if z[s,k]['khop']]
        assert z[s,0]['khop']
        arms={}
        for n in ('IND3','DIV','TGTA'):
            q=a[s,n]
            arms[n]=base[:3 if n=='IND3' else 1]+[unpack(p,p.get('code') or I.M.Y.code(q)) for p in q['ps'] if p['khop'] and p['r']]
        yield s,w,arms

def evaluate(s,w,arms,planner=plans):
    start,E=w['s0'],w['E']
    choices={}
    for n,arm in arms.items():
        g=Graph(start,E,[p for p,r in arm])
        assert all(g.states[t]==r for t,(p,r) in zip(g.targets,arm)),(s,n)
        choices[n]=planner(g,s)
    truth=I.M.rules(s)[0]
    lab=Graph(start,E,[arms['DIV'][0][0],truth])
    assert lab.states[lab.targets[1]]==w['rt']
    L=lambda q:lab.distance(lab.run(1,q),lab.targets[1])
    row=dict(seed=s,damage=loss(w['st'],w['rt']),base=L(()),eligible=len(lab.ids),
             oracle=[min(map(L,combinations(lab.ids,b))) for b in range(1,4)],arms={})
    for n,opts in choices.items():
        row['arms'][n]={k:[sum(map(L,opts[k,b]))/len(opts[k,b]) for b in (1,2,3)] for k,b0 in opts if b0==1}
    return row
if __name__=='__main__':
    for args in load():print(json.dumps(evaluate(*args)),flush=True)
