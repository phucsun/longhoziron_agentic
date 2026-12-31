"""Kiểm lại cận của dư địa. Mốc a0 CHỐT TRÊN TẬP KHÁC: H0 = E_i[max_a p_ia - p_ia0].
Ngây thơ (Jensen) lệch lên, chọn chéo lệch xuống: đúng về KỲ VỌNG. Phiên bản cũ lấy mốc tốt nhất trên cùng dữ liệu thì không."""
import random
R=random.Random(2)
def one(P,S):
    X=[[[R.random()<q for _ in range(S)] for q in p] for p in P];N=len(P);K=len(P[0]);h=S//2
    old=sum(max(sum(z)/S for z in x) for x in X)/N-max(sum(sum(x[j])/S for x in X)/N for j in range(K))
    nv=sum(max(sum(z)/S for z in x)-sum(x[0])/S for x in X)/N;cf=0
    if h:
        for A,B in((slice(0,h),slice(h,S)),(slice(h,S),slice(0,h))):
            for x in X: s=[sum(z[A]) for z in x];js=[j for j in range(K) if s[j]==max(s)];cf+=(sum(sum(x[j][B]) for j in js)/len(js)-sum(x[0][B]))/h/2/N
    return old,nv,cf
def show(nm,P,S,T=4000):
    H=sum(max(p)-p[0] for p in P)/len(P);z=[one(P,S) for _ in range(T)];print(nm,f'S={S} | H0 {H:.3f} | ngây thơ cũ {sum(a for a,_,_ in z)/T:.3f} | ngây thơ mốc chốt {sum(a for _,a,_ in z)/T:.3f} | chéo mốc chốt {sum(a for *_,a in z)/T:.3f}')
for S in(1,2,4): show('phản ví dụ Codex',[(.6,0),(0,.6)],S)
P=[]
for _ in range(200):
    b=R.betavariate(.78,.22);p=[b]*3
    if R.random()<.06: p=[.1]*3;p[R.randrange(3)]=.9
    P.append(p)
for S in(2,4): show('200 câu, 6% bổ trợ',P,S,300)
