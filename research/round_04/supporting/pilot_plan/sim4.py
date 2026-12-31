# Baseline mạnh hơn: "dead" = xoá trước mọi thành phần đã neo vào đầu chuỗi KHÁC thực thể câu hỏi (nhãn plan[0]). HẬU KIỂM, seed 40000+.
from sim2 import world,derive
from cbe2 import fit2
from cbe import comp,S
N=150
def dead(E,q,B,plan):
    while len(S(E))>B:
        c=next((c for e in E if e[1].split(' > ')[0]==plan[0] and e[0] not in q for c in [comp(E,e)] if not any(x in q for d in c for x in (d[0],d[2]))),None)
        if not c: break
        E=[e for e in E if e not in c]
    return E
def run(n,L,o,f,seed=40000):
    r=[0]*4; full=len('\n'.join('|'.join(e) for c in world(seed,n,L,o,0,True)[3] for e in c));B=int(f*full)
    for s in range(seed,seed+N):
        q,a,g,K=world(s,n,L,o,0,True)
        for i,(con,dd) in enumerate(((1,0),(1,1),(0,0),(0,1))):
            E=[]
            for c in K:
                E=list(dict.fromkeys(E+c))
                if dd: E=dead(E,q,B,g)
                E=fit2(E,q,B,con,g if con else None)
            r[i]+=derive(E,q,g,a)
    return '/'.join('%.2f'%(x/N) for x in r)
if __name__=='__main__':
    print('ghép / ghép+dead / không ghép / không ghép+dead')
    for n,L,o in ((4,2,'random'),(8,2,'random'),(4,2,'reverse'),(4,3,'reverse'),(4,3,'random'),(8,3,'random'),(4,4,'random'),(4,5,'random'),(4,5,'reverse')):
        print(f'n={n} L={L} {o}:',' '.join(f'{int(f*100)}%:'+run(n,L,o,f) for f in (.15,.3,.45,.6)),flush=True)
