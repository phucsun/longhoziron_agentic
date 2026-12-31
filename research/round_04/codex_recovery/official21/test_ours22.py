import ours22 as m
import unittest
def obj(v,u='id'):
    return dict(metadata=dict(uid=u,resourceVersion='12'),spec=v)
class Contracts(unittest.TestCase):
    def setUp(self):self.h=m.learner20.train()
    def plan(self,b,p,l):
        return m.plan(obj(b),obj(p),obj(l),self.h)
    def test_missing_not_null(self):
        ops,target=self.plan({},dict(a=None),dict(a=None,k=1))
        self.assertEqual((ops[1]['op'],target),('remove',dict(k=1)))
        self.assertEqual(ops[0]['path'],'/metadata/resourceVersion')
    def test_nested(self):
        def x(v):return dict(c=[dict(name='first',r=v)])
        ops,target=self.plan(x({}),x(dict(x=3)),x(dict(x=3,y=4)))
        self.assertEqual(target,x(dict(y=4)))
        self.assertEqual(ops[1]['path'],'/spec/c/0/r/x')
    def test_list_conflict(self):
        with self.assertRaises(m.policy.Refusal):
            self.plan({'a':[]},{'a':[1]},{'a':[1,2]})
    def test_replaced(self):
        with self.assertRaises(m.policy.Refusal):
            m.plan(obj({}),obj(dict(a=4)),obj(dict(a=4),'other'),self.h)
    def test_noop(self):
        self.assertEqual(len(self.plan({},dict(x=3),{})[0]),1)
    def test_delete_restore(self):
        ops,target=self.plan(dict(x=1),{},dict(y=2))
        self.assertEqual(ops[1]['op'],'add')
        self.assertEqual(target,dict(x=1,y=2))
    def test_explicit(self):
        self.assertEqual(self.plan(dict(x=1),dict(x=3),dict(x=3,y=4))[1],dict(x=1,y=4))
if __name__=='__main__':unittest.main()
