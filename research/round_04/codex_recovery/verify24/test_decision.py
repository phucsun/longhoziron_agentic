import unittest
from itertools import product
from decision import solve, intervals

class Test(unittest.TestCase):
    def test_projection(self):
        for k in range(1,6):
            for x,y,z,t,ref in product(range(k+1),repeat=5):
                rows=[(x,y,None),(z,t,None)]
                bands=intervals(k,rows,ref)
                for u in range(k+1):
                    targets=[min(k,a*ref+u) for a in range(2*k+2)
                             if all(min(k,a*r+u)==v for r,v,_ in rows)]
                    self.assertEqual(bands.get(u), (min(targets),max(targets)) if targets else None)

    def test_solvers(self):
        for a,u,x,z,ref in product(range(6),range(5),range(5),range(5),range(5)):
            rows=[(r,min(4,a*r+u),None) for r in (x,z)]
            def result(arm):
                reads=[]
                y,_=solve(arm,ref,rows,[],4,lambda:reads.append(u) or u)
                return y,len(reads)
            self.assertEqual(result('ours'),result('direct24'))
            self.assertEqual(result('envelope'),result('bounds'))
            self.assertIn(result('envelope')[0],(None,min(4,a*ref+u)))

if __name__=='__main__':
    unittest.main()
