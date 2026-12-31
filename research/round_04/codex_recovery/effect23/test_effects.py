from effects import Journal,compile_patch,learner20,policy
import unittest
class Test(unittest.TestCase):
 def test_indistinguishable(self):
    for chain,goal in [([],1),([3,2],2)]:
        j=Journal([dict(uid='u',spec=dict(n=1))])
        for i,v in enumerate([2]+chain):
            j.observe(dict(id=i,uid='u',self=i==0,spec=dict(n=v)))
        self.assertEqual(j.goal('u',dict(n=2),'ours',None),dict(n=goal))
        self.assertEqual(j.goal('u',dict(n=2),'three',None),dict(n=1))
        self.assertEqual(j.goal('u',dict(n=2),'owner',None),dict(n=goal))
 def test_drift(self):
    j=Journal([dict(uid='u',spec=dict(k=1))])
    with self.assertRaises(policy.Refusal):j.goal('u',dict(k=3),'ours',None)
 def test_delete(self):
    for arm in ('direct','ours','owner','three'):
        ops=compile_patch(arm,'u','5',dict(a=3),{},learner20.train())
        self.assertEqual([o['op'] for o in ops],['test','test','remove'])
if __name__=='__main__':unittest.main()
