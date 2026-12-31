"""Luật đóng sẽ kích hoạt ở đâu trên log E2? CHỈ đếm; sau khi mở đoạn lead sẽ thấy thứ khác nên đây không phải kết quả vòng kín.
bản 1: chỉ mở đoạn đã có mảnh. bản 2: mở mọi đoạn điểm cao chưa xem (kể cả reader không trích gì); chỉ đóng khi mọi đoạn điểm cao đã xem."""
import json,ax1,loop as L
O,E,CT=ax1.load();IX={o['id']:L.IX(CT[o['id']]) for o in O}
def go(v,K=2,th=.7,mx=3,cap=99):
    n=sv=tot=op=tk=0;lost=[];got=0
    for o in O:
        ix=IX[o['id']];S=set();M=set();k=0;end=None;G=set(o['g'])
        for t,r in enumerate(o['R']):
            new=set(r['led'])-S;S|=new
            if new:k=0
            else:
                s=ix(r['q']);m=max(s) or 1;J=[j for j in sorted(range(ix.N),key=lambda j:-s[j]) if s[j]>0 and s[j]>=th*m and j not in M and (v==2 or j in S)][:mx] if v else [];M|=set(J);op+=len(J);tk+=sum(len(ix.P[j]) for j in J)/3.75;k=0 if J else k+1
            if k==K or t+1==cap:end=t+1;break
        T=len(o['R']);tot+=T
        if end and end<T:
            n+=1;sv+=T-end;lat=set().union(*[set(x['led']) for x in o['R'][end:]]);d=(lat-S)&G
            if d-M:lost.append((o['id'],end,T,E[o['id']]['A']['strict']))
            got+=bool(d and d<=M)
    print(f'bản {v} K={K} trần={cap}: đóng sớm {n} câu, bớt {sv}/{tot} vòng ({100*sv/tot:.0f}%), mở {op} đoạn (~{tk/256:.0f} token/câu), mất đoạn vàng tới sau {len(lost)} câu ({sum(x[3] for x in lost)} đang đúng); đã thấy nhờ mở {got}');return lost
go(0,2);go(0,3);go(0,99,cap=6);go(1);go(2);print(go(2,1));go(2,2,cap=6);go(2,1,cap=6)
