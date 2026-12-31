"""Khi nào 'đã đủ chưa' (A) khác 'đọc thêm có đáng không' (B)? Tính chính xác, không mô phỏng ngẫu nhiên.
Một dữ kiện: có trong kho với xác suất r; mỗi lượt đọc tìm thấy với xác suất d nếu có; chi phí c; đúng = 1 khi tìm thấy.
Sau n lần hụt: r_n = r(1-d)^n/(1-r+r(1-d)^n). Giá trị đọc thêm một lượt = r_n·d − c. r_n giảm theo n nên luật nhìn một bước là tối ưu (trường hợp đơn điệu của bài toán dừng)."""
from functools import lru_cache
def rn(r,d,n): a=r*(1-d)**n;return a/(1-r+a)
def dp(r,d,c,H=60):   # quy hoạch động: số lần hụt liên tiếp thì bỏ
    v=[0.]*(H+2);go=[0]*(H+1)
    for n in range(H,-1,-1): p=rn(r,d,n)*d;x=p+(1-p)*v[n+1]-c;go[n]=x>0;v[n]=max(0,x)
    return v[0],next((n for n in range(H+1) if not go[n]),H)
def cap(r,d,c,m):     # luật cố định: bỏ sau m lần hụt
    v=0.
    for n in range(m-1,-1,-1): p=rn(r,d,n)*d;v=p+(1-p)*v-c
    return v
bad=0
for r in(.2,.5,.8,.95):
    for d in(.1,.3,.5,.8):
        for c in(.01,.03,.1):
            V,m=dp(r,d,c);my=next(n for n in range(200) if rn(r,d,n)*d<=c);bad+=abs(V-max(cap(r,d,c,k) for k in range(61)))>1e-12 or (my!=m and my<60)
print('48 cấu hình: số ca luật nhìn một bước ≠ quy hoạch động, hoặc luật đếm hụt tốt nhất ≠ tối ưu:',bad)
c=.03
def mix(g,obs):       # g: [(tỉ trọng, r, d)]; obs=1: thấy được loại câu; 0: chỉ đếm hụt; 'A': chỉ dừng khi đủ, hết ngân sách 15
    if obs==1:return sum(w*dp(r,d,c)[0] for w,r,d in g)
    if obs=='A':return sum(w*cap(r,d,c,15) for w,r,d in g)
    return max(sum(w*cap(r,d,c,m) for w,r,d in g) for m in range(61))
print('\nLợi ích ròng (đúng − 0,03·lượt đọc)       A: chỉ hỏi "đủ chưa" | đếm hụt tốt nhất | B: biết loại câu')
for n,g in(('mọi câu như nhau, r=0,8 d=0,5',[(1,.8,.5)]),('r luôn =1 (chắc chắn có)',[(1,1-1e-12,.5)]),('nửa có chắc r=0,95, nửa hiếm r=0,1; d=0,5',[(.5,.95,.5),(.5,.1,.5)]),('nửa dễ d=0,8, nửa khó d=0,15; r=0,8',[(.5,.8,.8),(.5,.8,.15)]),('khó thì có, dễ thì không: (r,d)=(0,9;0,15),(0,3;0,8)',[(.5,.9,.15),(.5,.3,.8)])):
    print(f'  {n:55s} {mix(g,"A"):.3f} | {mix(g,0):.3f} | {mix(g,1):.3f}')
