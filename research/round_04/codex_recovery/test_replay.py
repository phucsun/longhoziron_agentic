import unittest,random,json,ast
from pathlib import Path
from itertools import combinations
from replay import flat,loss,Graph,plans
from dev import I,load,G
from mutate import source,evidence
from witness import influence,select
from checks import probe

def rows(name):
    return [json.loads(x) for x in Path(__file__).with_name(name).read_text().splitlines()]

class Tests(unittest.TestCase):
    def test_metric(self):
        self.assertEqual(loss({'x':{'0':{'a':None}}},{'x':{'0':{'b':None}}}),2)
        self.assertEqual(loss({'x':{'0':{'a':1}}},{'x':{'0':{'a':2}}}),1)

    def test_reference_replay(self):
        for s,w,arms in load():
            h=arms['DIV'][0][0]
            t=I.M.rules(s)[0]
            g=Graph(w['s0'],w['E'],[h,t])
            rng=random.Random(s)
            for _ in range(24):
                Q=rng.sample(g.ids,rng.randrange(4))
                P=dict(t)
                def dynamic(state,e):
                    f=t if e['id'] in Q else h
                    return f[e['writer']](state,{k:e[k] for k in ('id','writer','input')})
                for k in ('shop','reorder','repricer'):P[k]=dynamic
                # Original replay passes events without preprocessing.
                expected=I.X.replay(w['s0'],w['E'],P,('agent',))[0]
                self.assertEqual(g.states[g.run(1,Q)],expected)

    def test_joint_counterexample(self):
        def ev(j,k,w):
            return dict(id=j,writer=k,input={},writes=w)
        def fixed(i):return lambda s,e:[('item','a',e['writer'],i)]
        def end(s,e):
            a=s['item']['a']
            return [('item','a','z',a['x']*a['y']),('item','a','x',0),('item','a','y',0)]
        E=[dict(id=0,writer='agent',input=dict(table='item',id='a',field='flag',value=1),writes=[('item','a','flag',1)])]
        E.extend([ev(1,'x',[]),ev(2,'y',[]),ev(3,'end',[])])
        g=Graph({'item':{'a':{}}},E,[dict(x=fixed(i),y=fixed(i),end=end) for i in (0,1)])
        l=lambda q:g.distance(g.run(1,q),g.targets[1])
        self.assertEqual([l(q) for q in [(),(1,),(2,),(1,2)]],[1,1,1,0])
        self.assertEqual(set(plans(g,0)['joint',2]),{(1,2)})

    def test_schedule_and_comparison(self):
        a=rows('v4_sau.jsonl')
        checks=rows('checks.jsonl')
        self.assertEqual(len(set((x['seed'],x['mask']) for x in checks)),84)
        for r,q in zip(a,[x for x in checks if x['mask']==7]):
            self.assertEqual(r['seed'],q['seed'])
            for k in ('support','early','constrained'):
                self.assertEqual(r['arms']['h0'][k],q['arms']['h0'][k])
            for label,choices in r['plans'].items():
                self.assertEqual(len(choices),20)
                self.assertTrue(all(len(set(xs))==len(xs)==int(label[-1]) for xs in choices))
        for v,expected in [('support',[26.05,17,8.8]),('constrained',[20,12,6.5])]:
            for j,t in enumerate(expected):
                self.assertAlmostEqual(sum(x['arms']['h0'][v][j] for x in a),t)

    def test_permutation_invariance(self):
        for s,w,arms in load():
            arg=(source(s),w['s0'],w['E'])
            scores,_,base=evidence(*arg)
            W,stats,peak=influence(*arg,scores,base)
            self.assertEqual(stats['tried'],sum(v for k,v in stats.items() if k!='tried'))
            opts=select(W,scores,s,peak)
            for b in (1,2,3):
                opt=min(tuple(sorted(scores[i] for i in Q)) for Q in combinations(scores,b))
                best=max(sum(peak[i] for i in Q) for Q in combinations(scores,b) if tuple(sorted(scores[i] for i in Q))==opt)
                for Q in opts['constrained',b]:
                    self.assertEqual(tuple(sorted(scores[i] for i in Q)),opt)
                    self.assertAlmostEqual(sum(peak[i] for i in Q),best)

    def test_cache(self):
        for n in ('DIV','TGTA'):
            a=[x for x in map(json.loads,(G/'doi_dev.jsonl').read_text().splitlines()) if x['cd']=='sau' and x['nh']==n]
            self.assertEqual(len(a),12)
            ps=[p for x in a for p in x['ps']]
            valid=lambda p:bool(p['khop'] and p['khac'])
            print(n,'first,final,tin,tout,turns',sum(valid(p.get('v0',p)) for p in ps),sum(valid(p) for p in ps),*(sum(x[k] for x in a) for k in ('tin','tout')),sum(len(x['turns']) for x in a))
if __name__=='__main__':unittest.main()
