"""Hai mắt xích, kho n=4, mỗi lượt đọc 1 đoạn. Tính CHÍNH XÁC bằng quy hoạch động trên lịch sử (Fraction không cần; kiểm chéo bằng mô phỏng).
Trước khi có mắt xích 1: đọc c thấy L1 với xs d, thấy L2 với xs dx (chưa biết cần gì). Có L1 rồi: thấy L2 với xs d. Thành công = thấy cả hai trong B lượt."""
import random,sys
from functools import lru_cache
n=4;C=range(n)
def world(R,k,ph):   # joint P(L1,L2); k nhỏ = nhọn; ph = mức L2 phụ thuộc L1
    g=lambda:[R.gammavariate(k,1)+1e-12 for _ in C];a=g();a=[x/sum(a) for x in a];m=g();m=[x/sum(m) for x in m];o={}
    for i in C:
        b=g();b=[x/sum(b) for x in b]
        for j in C: o[i,j]=a[i]*(ph*b[j]+(1-ph)*m[j])
    return o
class M:
    def __init__(z,W,d,dx): z.W,z.d,z.dx=W,d,dx;z.nx=lru_cache(None)(z._nx);z.V=lru_cache(None)(z._V);z.A=lru_cache(None)(z._A)
    # trạng thái s=(f1,f2,m0,m1): vị trí đã thấy hoặc None; số lần đọc từng đoạn trước/sau khi có L1
    def bel(z,s):
        f1,f2,m0,m1=s;o={}
        for (i,j),p in z.W.items():
            if f1 is not None and i!=f1 or f2 is not None and j!=f2: continue
            if f1 is None: p*=(1-z.d)**m0[i]
            if f2 is None: p*=(1-z.dx)**m0[j]*(1-z.d)**m1[j]
            if p>0:o[i,j]=p
        t=sum(o.values());return {k:v/t for k,v in o.items()} if t>0 else {}
    def _nx(z,s,c):   # [(xs, trạng thái mới)]
        f1,f2,m0,m1=s;b=z.bel(s);o={};add=lambda m:tuple(x+(k==c) for k,x in enumerate(m))
        for (i,j),p in b.items():
            q1=(z.d if i==c else 0) if f1 is None else 0;q2=0 if f2 is not None or j!=c else (z.dx if f1 is None else z.d)
            for y1,r1 in((1,q1),(0,1-q1)):
                for y2,r2 in((1,q2),(0,1-q2)):
                    if r1*r2>0: t=(c if y1 else f1,c if y2 else f2,add(m0) if f1 is None else m0,m1 if f1 is None else add(m1));o[t]=o.get(t,0)+p*r1*r2
        return [(p,t) for t,p in o.items()]
    def _V(z,s,B): return 1. if None not in s[:2] else 0. if B==0 else max(sum(p*z.V(t,B-1) for p,t in z.nx(s,c)) for c in C)
    cnt=staticmethod(lambda s:(s[0] is not None)+(s[1] is not None))
    def phu(z,s,c): return sum(p*(z.cnt(t)-z.cnt(s)) for p,t in z.nx(s,c))
    def _A(z,s,h): return 0. if h==0 or z.cnt(s)==2 else max(z.phu(s,c)+sum(p*z.A(t,h-1) for p,t in z.nx(s,c)) for c in C)
    def val(z,pol,B,s=(None,None,(0,)*n,(0,)*n)):
        if z.cnt(s)==2: return 1.
        if B==0: return 0.
        c=pol(z,s,B);cs=c if isinstance(c,list) else [c];return sum(p*z.val(pol,B-1,t) for x in cs for p,t in z.nx(s,x))/len(cs)
arg=lambda f:max(C,key=lambda c:(round(f(c),12),-c))
def greedy(z,s,B): return arg(lambda c:z.phu(s,c))                       # tăng số bằng chứng kỳ vọng ở lượt kế
def myop(z,s,B): return arg(lambda c:sum(p*(z.cnt(t)==2) for p,t in z.nx(s,c)))  # tăng P(thành công) tức thời
def look2(z,s,B): return arg(lambda c:z.phu(s,c)+(sum(p*z.A(t,1) for p,t in z.nx(s,c)) if B>1 else 0))
def fixed(z,s,B):                                                         # một danh sách từ đầu, xoay vòng
    q=[sum(p for (i,j),p in z.W.items() if i==c)+sum(p for (i,j),p in z.W.items() if j==c) for c in C];o=sorted(C,key=lambda c:-q[c]);return o[(sum(s[2])+sum(s[3]))%n]
def fixre(z,s,B):                                                         # xếp hạng lại CHỈ khi nhu cầu đổi, bỏ qua mọi bằng chứng âm trừ việc chưa đọc dưới nhu cầu hiện tại
    if s[0] is None: q=[sum(p for (i,j),p in z.W.items() if i==c) for c in C];m=s[2]
    else: q=[z.W[s[0],c] for c in C];m=s[3]
    return min(C,key=lambda c:(m[c],-q[c]))
def quen(z,s,B):                                                          # Bayes đủ trong nhu cầu hiện tại; khi có mắt xích 1 thì XOÁ bằng chứng âm trước đó (m0)
    return greedy(z,(s[0],s[1],(0,)*n if s[0] is not None else s[2],s[3]),B)
def myop2(z,s,B): return max(C,key=lambda c:(round(sum(p*(z.cnt(t)==2) for p,t in z.nx(s,c)),12),round(z.phu(s,c),12),-c))
rnd=lambda z,s,B:list(C)
def oracle(W,d,dx,B):   # biết vị trí
    from functools import lru_cache as L
    o=0
    for (i,j),p in W.items():
        @L(None)
        def f(a,b,B):
            if a and b: return 1.
            if B==0: return 0.
            v=[]
            for c in{i,j}:
                q1=d if c==i and not a else 0;q2=(d if a else dx) if c==j and not b else 0;v.append(sum((q1 if y else 1-q1)*(q2 if w else 1-q2)*f(a or y,b or w,B-1) for y in(0,1) for w in(0,1)))
            return max(v)
        o+=p*f(0,0,B)
    return o
POL={'greedy phủ':greedy,'nhìn trước 2 bước':look2,'xếp lại khi nhu cầu đổi, quên bằng chứng âm cũ':fixre,'Bayes trong nhu cầu, xoá bằng chứng âm khi đổi':quen,'P(thành công) tức thời, hoà thì theo phủ':myop2,'danh sách cố định':fixed,'greedy theo P(thành công) tức thời':myop,'ngẫu nhiên':rnd}
if __name__=='__main__':
    dx=float(sys.argv[1]);N=int(sys.argv[2]);B=4;R=random.Random(0);W0=world(R,.5,1);m=M(W0,.8,dx);v=m.val(greedy,B);h=0;T=40000   # kiểm chéo mô phỏng
    for _ in range(T):
        i,j=R.choices(list(W0),list(W0.values()))[0];s=(None,None,(0,)*n,(0,)*n)
        for k in range(B):
            if m.cnt(s)==2: break
            c=greedy(m,s,B-k);pre=s[0] is None;y1=s[0] is None and i==c and R.random()<.8;y2=s[1] is None and j==c and R.random()<(dx if pre else .8);a=lambda q:tuple(x+(u==c) for u,x in enumerate(q));s=(c if y1 else s[0],c if y2 else s[1],a(s[2]) if pre else s[2],s[3] if pre else a(s[3]))
        h+=m.cnt(s)==2
    assert abs(h/T-v)<.01,(h/T,v)
    for k in(.3,2):
        for d in(.5,.8,1.):
            S={q:0 for q in POL};S['tối ưu']=S['oracle vị trí']=0;worst=0;loses=0
            for _ in range(N):
                W=world(R,k,1);m=M(W,d,dx);opt=m.V((None,None,(0,)*n,(0,)*n),B);S['tối ưu']+=opt;S['oracle vị trí']+=oracle(W,d,dx,B)
                for q,f in POL.items(): x=m.val(f,B);assert x<=opt+1e-9;S[q]+=x;q=='greedy phủ' and (worst:=max(worst,opt-x))
                loses+=opt-m.val(greedy,B)>.01
            print(f'dx={dx} prior {"nhọn" if k<1 else "bẹt"} d={d} | tối ưu {100*S["tối ưu"]/N:.1f} |',' | '.join(f'{q} {100*(S[q]-S["tối ưu"])/N:+.1f}' for q in POL),f'| oracle {100*S["oracle vị trí"]/N:.1f} | greedy phủ thua >1 điểm ở {100*loses/N:.0f}% bài, tệ nhất {100*worst:.1f}')
