# Kiểm chứng phản biện Codex L2. Trích hoàn hảo, seed 20000+. Chấm chặt: đúng chuỗi quan hệ có hướng từ Q tới đáp án.
import random,sys
from cbe import fit,FN,LN,CI
def world(s,n,L,order,late,short):
    r=random.Random(s); ents=[f'{a} {b}' for a in FN for b in LN]; r.shuffle(ents); it=iter(ents)
    lab=['f','m','b','k','w'] if short else ['founded by','married to','born in','employed by','located in']
    ch=[]
    for i in range(n):
        node=[f'Firm{chr(65+i)}x']+[next(it) for _ in range(L-1)]+[f'City{i:02d}']; ch.append([(node[h],lab[h],node[h+1]) for h in range(L)])
    j=r.randrange(n); q=ch[j][0][0]; goal=[e[1] for e in ch[j]]; ans=ch[j][-1][2]
    K=[[c[h] for c in ch] for h in range(L)]
    if order=='reverse': K=K[::-1]
    elif order=='random':
        E=[e for c in ch for e in c]; r.shuffle(E); K=[E[i::L] for i in range(L)]
    if r.random()<late and L>=3:                      # câu hỏi đi vào giữa chuỗi: Q nối thẳng tới nút trung gian, đến sau cùng
        x=ch[j][-1][0]; q='QueryZ'; K.append([(q,'z',x)]); goal=['z',ch[j][-1][1]]
    for k in K: r.shuffle(k)
    return q,ans,goal,K
def derive(E,q,goal,ans):
    st={(q,0)}; todo=[(q,0)]
    while todo:
        v,i=todo.pop()
        if i==len(goal):
            if v==ans: return True
            continue
        for a,l,b in E:
            p=l.split(' > ')
            if a==v and p==goal[i:i+len(p)] and (b,i+len(p)) not in st: st.add((b,i+len(p))); todo.append((b,i+len(p)))
            pr=[x[1:] if x[0]=='~' else '~'+x for x in reversed(p)]
            if b==v and pr==goal[i:i+len(p)] and (a,i+len(p)) not in st: st.add((a,i+len(p))); todo.append((a,i+len(p)))
    return False
def run(n,L,order,late,short,B,N=120):
    o=[]
    for con in (1,0):
        k=0
        for s in range(20000,20000+N):
            q,a,g,K=world(s,n,L,order,late,short); E=[]
            for c in K: E=fit(E+c,q,B,con)
            k+=derive(E,q,g,a)
        o.append(k/N)
    return o
if __name__=='__main__':
    print('ký tự toàn bộ fact | contract / nocontract theo B')
    for n,L,order,late,short in ((4,3,'reverse',0,False),(4,3,'reverse',0,True),(4,3,'random',0,True),(4,5,'reverse',0,True),(4,5,'random',0,True),(8,3,'random',0,True),(4,3,'reverse',1,True),(4,3,'random',1,True)):
        full=len('\n'.join('|'.join(e) for c in world(20000,n,L,order,late,short)[3] for e in c))
        print(f'n={n} L={L} {order} muộn={late} mã ngắn={short} full={full}:',' '.join('%d%%:%.2f/%.2f'%(f*100,*run(n,L,order,late,short,int(f*full))) for f in (.2,.3,.4,.5,.6,.75)),flush=True)
