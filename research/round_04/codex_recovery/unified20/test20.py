"""Small contract tests independent of evaluation labels or cluster access."""
import unittest
import itertools
from footprint20 import decide
from vector20 import learner20,authorize
import policy

def version(a,b):
    return dict(uid='same',data=dict(a=a,b=b))

class TestRecovery(unittest.TestCase):
    def test_shift_and_support(self):
        new=('env',False,True)
        cache=('cache',True,True)
        history=[(new,1)]*10+[(cache,1),(cache,0)]
        model=learner20.Evidence(history)
        self.assertEqual(model.estimate(cache,'full'),.5)
        self.assertEqual(model.estimate(('cache',False,True),'full'),.5)
        self.assertLess(model.estimate(new,'full'),.1)
        self.assertEqual(learner20.Evidence(history+[(new,0)]).estimate(new,'full'),.5)
        self.assertEqual(learner20.Evidence([]).estimate(new,'full'),.5)

    def test_joint_reachability(self):
        b,p,l=version(0,0),version(1,0),version(1,1)
        with self.assertRaises(policy.Refusal):
            authorize(b,p,l,dict(x='a',y='b'),policy)
        # For the allowed actions enumerate their *actual* states independently.
        for x,y,auth in itertools.product(range(2),repeat=3):
            reader=policy.Reader('pod','a','env',False,{'recreate'} if auth else set())
            observed=dict(x=x,y=y)
            target=dict(x=0,y=y)
            possible=[(observed,{})]+([(dict(x=0,y=1),{'pod':'recreate'})] if auth else [])
            feasible=[plan for outcome,plan in possible if outcome==target]
            for mode in ('full','direct'):
                calls=[]
                def probe(names):
                    calls.append(names)
                    return observed
                try:
                    patch,plan=decide(policy,reader,dict(x='a',y='b'),b,p,l,probe,mode,[],{})
                    self.assertEqual(patch,dict(a=0))
                    self.assertTrue(feasible)
                    self.assertEqual(plan,feasible[0])
                except policy.Refusal:
                    self.assertFalse(feasible)
                self.assertEqual(calls,[['x','y']])

    def test_vector_budget(self):
        b,p=version(0,0),version(1,1)
        readers=[policy.Reader(k,k,'env',False,{'recreate'}) for k in ('a','b')]
        for x,y in itertools.product(range(2),repeat=2):
            def probe(names):
                self.assertEqual(names,['a','b'])
                return dict(a=x,b=y)
            _,plan=learner20.choose(policy,b,p,p,readers,probe,'shared',[],{},
                                    groups=dict(a='pod',b='pod'),budget=1)
            self.assertEqual(plan,{'pod':'recreate'} if x or y else {})
        with self.assertRaises(policy.Refusal):
            learner20.choose(policy,b,p,p,readers,lambda ns:{ns[0]:0},'direct',[],{},budget=1)

    def test_identity(self):
        b,p=version(0,0),version(1,0)
        with self.assertRaises(policy.Refusal):
            policy.root(b,p,dict(p,uid='new'))
        with self.assertRaises(policy.Refusal):
            policy.root(b,p,version(2,1))

if __name__=='__main__':
    unittest.main()
