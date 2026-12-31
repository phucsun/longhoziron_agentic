"""Tách nguồn lợi ích của belief trên dữ liệu giả: cộng dồn điểm tra cứu cũ, hay các lần đọc hụt? Đọc HẾT mọi chunk hay chỉ đọc k chunk đầu mỗi vòng.
d đồng nhất; cùng câu chữ thì reader tất định: chunk đã hụt sẽ hụt lại, trừ khi vòng sau đổi cách hỏi (xs c). Mục tiêu đứng yên để cô lập hiệu ứng."""
import random,math
from concurrent.futures import ProcessPoolExecutor as E
def sim(n,mu,k,c,d=.5,N=3000,T=5):
    out={}
    for nm,(ud,uh) in {'quên':(0,0),'chỉ điểm cũ':(1,0),'chỉ lần hụt':(0,1),'cả hai':(1,1)}.items():
        R=random.Random(1);doc=ok=0
        for _ in range(N):
            L=R.randrange(n);S=[0.]*n;H=[1.]*n;cur=set();see=R.random()<d
            for t in range(T):
                if t and R.random()<c: see=R.random()<d;H=[h*(1-d) if j in cur else h for j,h in enumerate(H)];cur=set()   # đổi cách hỏi: lần đọc mới độc lập, mỗi cách hỏi cũ đã hụt nhân (1−d)
                z=[mu*(R.gauss(mu if j==L else 0,1))-mu*mu/2 for j in range(n)];S=[a*ud+b for a,b in zip(S,z)]
                w=[s+(math.log(max(0. if j in cur else h,1e-9)) if uh else 0) for j,(s,h) in enumerate(zip(S,H))];o=sorted(range(n),key=lambda j:-w[j])[:k];hit=0
                for j in o:
                    doc+=1
                    if j==L and see: hit=1;break
                    cur.add(j)
                if hit: ok+=1;break
        out[nm]=(doc/N,100*ok/N)
    return out
def f(a): return a,sim(*a)
if __name__=='__main__':
    G=[(n,mu,k,c) for n,mu in((4,2.),(28,2.),(28,1.)) for k in(n,2) for c in(0.,.5,1.)]
    print('n, độ mạnh tra cứu, đọc tối đa mỗi vòng, xs đổi cách hỏi → số chunk đã đọc / % câu tìm được sau 5 vòng')
    with E(4) as e:
        for a,o in e.map(f,G): print(a,' | '.join(f'{n} {x:.1f}/{y:.0f}%' for n,(x,y) in o.items()))
