import unittest
from core import decide,learn
from partial import certified_edits

class Test(unittest.TestCase):
    def test_identical_receipt(self):
        fs=[lambda x,u:u, lambda x,u:min(4,x+u)]
        obs=[(2,3,None)]
        self.assertEqual(decide(fs,range(5),obs,1),(None,0))
        for u,y in [(3,3),(1,2)]:
            self.assertEqual(decide(fs,range(5),obs,1,lambda:u),(y,1))
        self.assertEqual(learn(fs,range(5),[[(0,1,None),(1,2,None)]]),fs[1:])
    def test_shared_shock(self):
        self.assertEqual(learn([lambda x,u:u],range(2),[[(0,0,None),(1,1,None)]]),[])
    def test_partial(self):
        w=[dict(x=1,y=i,z=1) for i in range(2)]
        self.assertEqual(certified_edits(dict(x=2,y=0,z=0),w,['x','y']),{'x':1})
        self.assertEqual(certified_edits({},[],[]),{})
