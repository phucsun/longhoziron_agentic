"""simr3: như simr2, thêm TOP2 (Codex 75). Cùng đồ thị, cùng seed. Sửa sau Codex 74: trung bình tỉ số từng đồ thị (đúng tiêu chí khoá) + luật rẻ COST+ (hậu nghiệm): chi phí tính lại x tỉ lệ tương lai nút còn hợp lệ / kích thước."""
import random,itertools,sys
from simr import inst,need
def run(n,sh,sk,fr,seed=0):
    r=random.Random(f'{seed}{sh}{sk}{fr}');G={'TOP2':[],'COST':[],'COST+':[],'GREEDY':[]};sk0=0
    for _ in range(n):
        N,g,c0,U,sc,cand=inst(r,sh,sk);sz=lambda S:sum(N[v]['size'] for v in S);B=max(1,int(fr*sz(cand)));C=lambda S:sum(need(N,c,g,S&val) for c,val in sc)/len(sc)
        best=min(C(set(T)) for k in range(len(cand)+1) for T in itertools.combinations(cand,k) if sz(T)<=B)
        own=lambda v:need(N,c0,v,set());val=lambda v:sum(v in x for _,x in sc)/len(sc)
        def fill(key):
            S=set()
            for v in sorted(cand,key=lambda v:-key(v)):
                if key(v)>0 and sz(S)+N[v]['size']<=B:S.add(v)
            return S
        S=set()
        while 1:
            b=C(S);x=[z for z in(((b-C(S|{v}))/N[v]['size'],v) for v in cand if v not in S and sz(S)+N[v]['size']<=B) if z[0]>1e-9]
            if not x:break
            S.add(max(x)[1])
        z=cand[:];r.shuffle(z);o=[];qq=[g]
        while qq:
            v=qq.pop(0)
            if v in o:continue
            o.append(v)
            if not N[v]['src']:
                for kk,_ in N[v]['alt'][:2]:qq+=kk
        T2=set()
        for v in o:
            if v in cand and sz(T2)+N[v]['size']<=B:T2.add(v)
        if best<1e-9:sk0+=1;continue
        for k,T in(('TOP2',T2),('COST',fill(lambda v:own(v)/N[v]['size'])),('COST+',fill(lambda v:own(v)*val(v)/N[v]['size'])),('GREEDY',S)):G[k].append(100*(C(T)/best-1))
    q=random.Random(1);print(f'n={n} bỏ {sk0} (tối ưu=0) chia sẻ={sh} lệch={sk} ngân sách={fr:.0%}',end=' ')
    for k,L in G.items():b=sorted(sum(q.choices(L,k=len(L)))/len(L) for _ in range(1000));print(f'| {k} +{sum(L)/len(L):.1f}% [{b[25]:.0f};{b[975]:.0f}]',end=' ')
    print()
if __name__=='__main__':
    for fr in(.25,.5):
        for sh,sk in((1,1),(1,0),(0,1)):run(150,sh,sk,fr)
