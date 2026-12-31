import unittest
from keyed import encode,decode,Keyed,policy

class Keys(unittest.TestCase):
 def test_colliding_keys(self):
    with self.assertRaises(policy.Refusal):
        encode(dict(ports=[dict(port=80,protocol='TCP')]*2),'Service')
 def test_composite(self):
    x=dict(ports=[dict(port=80,protocol=p) for p in ('TCP','UDP')])
    z=encode(x,'Service')
    self.assertEqual(decode(z,'Service',z),x)
 def test_added_sibling(self):
    def port(n):return dict(port=n,protocol='TCP')
    def state(v):return dict(kind='Service',uid='u',spec=dict(ports=list(map(port,v))))
    j=Keyed([state([1])])
    j.observe(dict(state([1,2]),id=1,self=True))
    j.observe(dict(state([1,2,3]),id=2,self=False))
    for m in ('three','ours','owner','direct'):
        self.assertEqual(j.goal('u',state([1,2,3])['spec'],m,None),state([1,3])['spec'])
if __name__=='__main__':unittest.main()
