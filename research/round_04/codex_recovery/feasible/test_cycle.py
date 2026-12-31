import unittest,ast
from c8 import *
from c7 import Recourse
from independent import render,compile_sample,tran
from witness import influence
class Test(unittest.TestCase):
    def test_guards(self):
        rng=random.Random(45)
        for _ in range(250):
            atoms=range(6)
            rand=lambda:frozenset(k for k in atoms if rng.randrange(2))
            t=rand();neg=[rand() for _ in range(rng.randrange(10))]
            g=guard(t,neg)
            by_enum=next((n for n in range(3) for q in itertools.combinations(atoms,n) if all(set(q)&(t^z) for z in neg)),None)
            self.assertEqual(None if g is None else len(g),by_enum)
            if g is not None:self.assertTrue(all(any((k in z)!=b for k,b in g) for z in neg))
    def test_missing_branch(self):
        src="""def shop(s,e):
    return [('item','a','y',0)]"""
        alt="""def shop(s,e):
    x=s['item']['a']['x']
    if x>0:return [('item','a','y',2*x+3)]
    return [('item','a','y',0)]"""
        start={'item':{'a':{'x':2,'y':0}},'cat':{}}
        E=[dict(id=1,writer='agent',input=dict(table='item',id='a',field='x',value=0),writes=[['item','a','x',0]]),
           dict(id=2,writer='shop',input={},writes=[['item','a','y',0]])]
        h=model(src);t=model(alt)
        self.assertEqual(check(h,start,E),check(t,start,E))
        _,_,p=influence(src,start,E,[2],start)
        self.assertEqual(p[2],0)
        g=Cube(dict(s0=start,E=E),[h,t])
        self.assertEqual(g.dist(*g.targets),1)
        self.assertEqual(g.costs((2,)),0)
        self.assertEqual(g.costs(()),1)
    def test_differential(self):
        for s,w,arms in load():
            models=[h for h,r in arms['DIV']]
            ref=Graph(w['s0'],w['E'],models)
            g=Cube(w,models)
            self.assertEqual(ref.ids,g.ids)
            rng=random.Random(s)
            for i in range(len(models)):
                for _ in range(10):
                    Q=sorted(rng.sample(g.ids,3))
                    self.assertEqual(g.states[g.run(i,Q)[0]],ref.states[ref.run(i,Q)])
            self.assertEqual(report(0,w['rt'],w)['inv'],0)
    def test_dynamic(self):
        # Independent recursion over possible first question times, not ask/skip.
        for s,w,arms in load():
            g=Cube(w,[h for h,r in arms['DIV']]);tree=Tree(g)
            def brute(ix,Q,b):
                best=sum(g.dist(g.run(i,Q)[0],g.targets[i]) for i in ix)
                if not b:return best
                for j in g.ids:
                    if Q and j<=Q[-1]:continue
                    q=Q+(j,)
                    cells=collections.defaultdict(list)
                    for i in ix:cells[g.run(i,q)[1]].append(i)
                    best=min(best,sum(brute(c,q,b-1) for c in cells.values()))
                return best
            self.assertEqual(tree.dp(0,0,tree.all,2)[0],brute(tree.all,(),2))
            for b in (1,2,3):
                total=0
                for i,h in enumerate(g.h):
                    y,q,ood=tree.execute(b,lambda x,e:call(h,x,e))
                    self.assertFalse(ood)
                    self.assertLessEqual(len(q),b)
                    total+=loss(y,g.states[g.targets[i]])
                self.assertEqual(total,tree.dp(0,0,tree.all,b)[0])
    def test_conditioning(self):
        for s,w,arms in load():
            g=Cube(w,[h for h,r in arms['DIV']])
            r=Recourse(g)
            for Q in itertools.combinations(g.ids,2):
                self.assertLessEqual(sum(v[0] for v in r.partition(Q).values()),g.costs(Q))
                for x,y,z in [g.effect(Q[0])]:self.assertLessEqual(abs(z),y+1e-8)
    def test_numeric_renderer(self):
        for s in range(1300,1312):
            w=I.ca(s,'sau');p=tran.truth(s)
            m=model(compile_sample(p))
            self.assertEqual(check(m,w['s0'],w['E']),w['st'])
            g=Cube(w,[m])
            self.assertEqual(g.states[g.base],w['rt'])
    def test_data(self):
        a=rows('independent.jsonl')
        self.assertEqual(set((r['seed'],r['n']) for r in a),set(itertools.product(range(61000,61064),(1,3))))
        self.assertEqual(len(a),128)
        self.assertEqual(sum(bool(x['errors']) for x in rows('transfer.jsonl')),232)
        for row in rows('c5.jsonl'):
            for k in row['arms']:
                for a,b,c in row['arms'][k]['effects'].values():
                    self.assertLessEqual(abs(c),b+1e-9)
                    if not a:self.assertEqual(b,0)
if __name__=='__main__':unittest.main()
