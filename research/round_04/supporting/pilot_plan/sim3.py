# Trích hoàn hảo, mã ngắn cho mọi nhánh, chấm chặt. Seed 30000+ (mới).
import sys
from sim2 import world,derive
from cbe2 import fit2
N=120
def run(n,L,o,late,f):
    r=[0]*4;z=0
    full=len('\n'.join('|'.join(e) for c in world(30000,n,L,o,late,True)[3] for e in c));B=int(f*full)
    for s in range(30000,30000+N):
        q,a,g,K=world(s,n,L,o,late,True)
        for i,(con,plan,flt) in enumerate(((1,None,0),(1,g,0),(0,None,0),(0,None,1))):   # ghép mù | ghép theo plan | không ghép | không ghép + lọc fact ngoài plan
            E=[]
            for c in K: E=fit2(E+[e for e in c if e[1] in g or not (flt or plan)],q,B,con,plan)
            r[i]+=derive(E,q,g,a)
    return '/'.join('%.2f'%(x/N) for x in r)
print('ghép mù / ghép theo plan / không ghép / không ghép + lọc theo plan')
for n,L,o,late in ((4,3,'reverse',0),(4,3,'random',0),(4,5,'reverse',0),(4,5,'random',0),(4,3,'reverse',1),(4,5,'random',1),(4,3,'forward',0)):
    print(f'n={n} L={L} {o} muộn={late}:',' '.join(f'{int(f*100)}%:'+run(n,L,o,late,f) for f in (.15,.3,.45,.6)),flush=True)
