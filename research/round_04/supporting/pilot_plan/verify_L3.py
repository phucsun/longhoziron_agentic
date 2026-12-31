# Kiểm chứng Codex L3. Baseline path: giữ đủ cạnh, ghi x|r|y|s|z (nút giữa một lần); tràn thì xoá ứng viên chết trước, rồi thành phần dài nhất ngoài câu hỏi.
import json
from sim2 import world,derive
from cbe2 import fit2
from cbe import comp,S
def paths(E):
    E=list(E);o=[]
    while E:
        p=[E.pop(0)];g=True
        while g:
            g=False
            for e in E:
                if e[0]==p[-1][2]: p.append(e);E.remove(e);g=True;break
                if e[2]==p[0][0]: p.insert(0,e);E.remove(e);g=True;break
        o.append(p)
    return o
def size(E): return sum(len(p[0][0])+sum(len(e[1])+len(e[2])+2 for e in p) for p in paths(E))+max(0,len(paths(E))-1)
def fitp(E,q,B,plan,con):
    from cbe2 import merge
    E=list(dict.fromkeys(E))
    def cs(): 
        o=[];s=set()
        for e in E:
            if e not in s: c=comp(E,e);s|=c;o.append(c)
        return o
    while size(E)>B:
        free=[c for c in cs() if not any(x in q for d in c for x in (d[0],d[2]))]
        dead=[c for c in free if any(e[1].split(' > ')[0]==plan[0] for e in c)]
        if dead: E=[e for e in E if e not in dead[0]];continue
        if con:
            h=None
            for i,a in enumerate(E):
                for v in (a[0],a[2]):
                    inc=[e for e in E if v in (e[0],e[2])]
                    if v not in q and len(inc)==2 and (m:=merge(*inc,v,plan)) and m[0]!=m[2]: h=(inc,m);break
                if h:break
            if h: k=min(E.index(e) for e in h[0]);E=[e for e in E if e not in h[0]];E.insert(k,h[1]);continue
        if free: w=max(free,key=lambda c:size([e for e in E if e in c]));E=[e for e in E if e not in w];continue
        E.pop(0)
    return E
if __name__=='__main__':
    L=[json.loads(l) for l in open('main.jsonl')]
    same=0
    for d in L:
        x=d['late'];X=[[tuple(e) for e in c] for c in x['ext']];B=len(S(sum(X,[])))*45//100;R=[]
        for pl in (['w','b'],None):
            E=[]
            for c in X:E=fit2(E+[e for e in c if e[1] in ('w','b')],x['q'],B,1,pl)
            R.append(E)
        same+=R[0]==R[1]
    print('late: blind+lọc giống hệt plan',same,'/40')
    N=150;print('ghép+path / path không ghép, theo ngân sách (mới, seed 50000+)')
    for n,Lh,o in ((4,3,'reverse'),(8,3,'reverse'),(4,3,'random'),(4,4,'random'),(4,5,'random'),(8,5,'random'),(4,5,'reverse'),(8,5,'reverse')):
        full=size([e for c in world(50000,n,Lh,o,0,True)[3] for e in c]);out=[]
        for f in (.3,.45,.6,.75):
            r=[0,0]
            for s in range(50000,50000+N):
                q,a,g,K=world(s,n,Lh,o,0,True)
                for i in (0,1):
                    E=[]
                    for c in K:E=fitp(E+c,q,int(f*full),g,1-i)
                    r[i]+=derive(E,q,g,a)
            out.append('%d%%:%.2f/%.2f'%(f*100,r[0]/N,r[1]/N))
        print(f'n={n} L={Lh} {o}:',' '.join(out),flush=True)
