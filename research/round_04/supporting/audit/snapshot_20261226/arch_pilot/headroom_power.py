"""Mô phỏng thiết kế đo dư địa chọn chiến lược. K chiến lược, S seed mỗi ô, N câu.
Dư địa thật H = E[max_j p_ij] - max_j E[p_ij]. Ngây thơ: max của trung bình S seed (lệch lên). Chéo: chọn trên nửa seed, chấm nửa kia (lệch xuống). Khoảng [chéo, ngây thơ] kẹp H về kỳ vọng."""
import random
def sim(N,K,S,rho,a,R):
    """rho: tỉ lệ câu có bổ trợ thật (một chiến lược ngẫu nhiên tốt hẳn, còn lại kém)"""
    H=[];P=[]
    for _ in range(N):
        b=R.betavariate(.78*a,.22*a);p=[b]*K
        if R.random()<rho: p=[.1]*K;p[R.randrange(K)]=.9
        P.append(p)
    fx=max(sum(p[j] for p in P)/N for j in range(K));true=sum(max(p) for p in P)/N-fx
    X=[[[R.random()<q for _ in range(S)] for q in p] for p in P];m=[[sum(z)/S for z in x] for x in X];bf=max(sum(r[j] for r in m)/N for j in range(K));nv=sum(max(r) for r in m)/N-bf
    h=S//2;cf=0
    for A,B in((slice(0,h),slice(h,S)),(slice(h,S),slice(0,h))):
        f=max(range(K),key=lambda j:sum(sum(x[j][A]) for x in X))
        for x in X: s=[sum(z[A]) for z in x];M=max(s);js=[j for j in range(K) if s[j]==M];cf+=(sum(sum(x[j][B]) for j in js)/len(js)-sum(x[f][B]))/len(x[f][B])/2
    return true,nv,cf/N
R=random.Random(1)
for rho in(0,.06):
    for N,S in((100,2),(200,2),(200,4),(400,4)):
        Z=[sim(N,3,S,rho,1,R) for _ in range(300)];q=lambda i,a:100*sorted(z[i] for z in Z)[int(a*300)]
        print(f'bổ trợ thật {rho:.0%} câu | N={N} S={S} lượt chạy={N*3*S} | dư địa thật TB {q(0,.5):.1f} | ngây thơ {q(1,.5):.1f} [{q(1,.05):.1f};{q(1,.95):.1f}] | chéo {q(2,.5):.1f} [{q(2,.05):.1f};{q(2,.95):.1f}]')
