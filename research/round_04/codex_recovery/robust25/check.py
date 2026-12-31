from adapter import recover
from itertools import product
def run():
    n=0
    for x,y,u,r,b,s in product(range(2,6),range(5),range(5),range(15),range(3),[[0,1],[1]]):
        if min(4,r)!=y:continue
        decisions=[]
        for m in ('simple','learned'):
            log=[]
            def read(q):
                log.append(q)
                return [u,r][q]
            d=recover(m,True,1,x,y,[[(3,0,2),(5,0,3)]],s,b,read)
            decisions.append((d,log))
        assert decisions[0]==decisions[1],(x,y,u,r,b,s,decisions)
        n+=1
    print(n)
if __name__=='__main__':run()
