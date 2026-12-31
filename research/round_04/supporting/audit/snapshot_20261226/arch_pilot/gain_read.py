"""CPU. Phần reader THÊM so với tra top-k đoạn BM25, theo từng truy vấn và cộng dồn cả câu. python gain_read.py [p7|e2]"""
import sys
from p7_supp import *
for k in(3,5):
    ev=out=only=onlyR=onlyB=0;ql=[];qs=0
    for x,d in zip(Q,D):
        L=set();RD=set()
        for (sc,sp,E),z in zip(x['R'],d[3]):
            top={p for a,p in sorted(zip(sp,x['ps']),key=lambda t:-t[0])[:k] if a>0};g=set().union(*E)&x['gp'];ev+=len(g);miss=g-top;out+=len(miss);L|=top;RD|=g;qs+=bool(miss)
            if miss and k==5: ql.append((x['id'],z['q'][:90],[p.split('\n')[0][:40] for p in miss]))
        only+=bool((RD-L));onlyR+=len(RD-L);onlyB+=len((L&x['gp'])-RD)
    print(f'{SRC} top-{k}: lượt trích vàng của reader nằm ngoài top-{k}: {out}/{ev} | cả câu: đoạn vàng chỉ reader có {onlyR}, chỉ BM25 có {onlyB} | số câu reader thêm được {only}/{len(Q)}')
print(*ql,sep='\n')
