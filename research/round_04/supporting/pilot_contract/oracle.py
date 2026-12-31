# Trần cơ chế: trích hoàn hảo, đo tỉ lệ chuỗi đúng còn suy ra được từ memory cuối. Seed 5000+.
import re,sys
from cbe import *
def gold(c):
    E=[]
    for r,p in (('born in',r'([A-Z]\w+ [A-Z]\w+) was born in (\w+)'),('married to',r'([A-Z]\w+ [A-Z]\w+) is married to ([A-Z]\w+ [A-Z]\w+)'),('founded by',r'(\w+) was founded by ([A-Z]\w+ [A-Z]\w+)')):
        E+=[(a,r,b) for a,b in re.findall(p,c)]
    return E
def reach(E,q,a):
    f=re.search(r'founder of (\w+)',q)[1]; seen={f}
    for _ in range(5):
        for x,r,y in E:
            if x in seen: seen.add(y)
            elif y in seen: seen.add(x)
    return a in seen
if __name__=='__main__':
    n=200
    for o,ch in (('linkable',1),('unlinkable',1),('linkable',0),('unlinkable',0)):
        for B in (90,120,150,180,210,260,300,400):
            v=[]
            for con in (1,0):
                k=0
                for s in range(5000,5000+n):
                    x=inst(s);E=[]
                    for c in x[o]: E=fit(E+gold(c),x['q'],B,con,ch)
                    k+=reach(E,x['q'],x['a'])
                v.append(k/n)
            print(o,'chain-evict' if ch else 'fifo',B,'contract %.2f nocontract %.2f'%tuple(v))
