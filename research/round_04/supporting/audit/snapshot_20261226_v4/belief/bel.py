"""Cập nhật belief cho MỘT mắt xích đang cần, dạng đóng O(Σ|A|), không gian log.
L ∈ {0..n-1, ∅} (∅ = phần tử cuối), G ~ Bernoulli(g) = mắt xích này reader có đọc ra được không (dùng chung mọi lượt).
Mỗi lượt đọc (A, a, f, Y): a có thể khác nhau theo truy vấn; lượt đọc cũ dưới nhu cầu khác vào đây với a nhỏ.
Exact khi: đúng một đoạn cần, L cố định, các báo cáo độc lập khi biết (L,G). Gọi lại y hệt ở reader tất định KHÔNG phải lượt mới: đừng đưa vào."""
import math
ln=lambda x:math.log(x) if x>0 else -math.inf
def lse(v):
    m=max(v);return m if m==-math.inf else m+math.log(sum(math.exp(x-m) for x in v))
def update(prior,reads,g):
    n=len(prior)-1;b0=0.;Z0=0;d={};zf={}      # b0: log-lik khi không đoạn nào là đích; Z0: số thừa số bằng 0 của nó
    for A,a,f,Y in reads:
        for j in A:
            p1=a if j in Y else 1-a;p0=f if j in Y else 1-f
            if p0>0: b0+=ln(p0)
            else: Z0+=1;zf[j]=zf.get(j,0)+1
            d[j]=d.get(j,0.)+(ln(p1)-(ln(p0) if p0>0 else 0.))   # bỏ thừa số 0 ra khỏi b0, đếm riêng
    base=b0 if Z0==0 else -math.inf;L1=[]
    for j in range(n): L1.append((b0+d.get(j,0.)) if Z0==zf.get(j,0) else -math.inf)
    r0=[ln(p)+ln(1-g)+base for p in prior];r1=[ln(prior[j])+ln(g)+L1[j] for j in range(n)]+[ln(prior[n])+ln(g)+base];z=lse(r0+r1)
    if z==-math.inf: return None
    return [math.exp(lse([x,y])-z) for x,y in zip(r0,r1)],math.exp(lse(r1)-z),z
def draft(w,p,batches,d):   # bản nháp ở tài liệu 37 mục 5, cộng ∅
    w=list(w);p=[list(x) for x in p]
    for A in batches:
        Z=[1-d*sum(x[j] for j in A) for x in p];p=[[v*(1-d*(j in A))/z if z else 0 for j,v in enumerate(x)] for x,z in zip(p,Z)];s=sum(a*z for a,z in zip(w,Z));w=[a*z/s for a,z in zip(w,Z)]
    return w,p,[sum(a*x[j] for a,x in zip(w,p)) for j in range(len(p[0]))]
