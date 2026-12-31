import random,math,sys
from fractions import Fraction as F
from bel import update,draft
from ref_codex import ref
R=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 0);nN=none=0;mx=0
rf=lambda:F(R.choice([0,0,1,2,3,5,7,9,10,10]),10)
def prior(n,z=True):
    w=[R.randint(0 if z else 1,9) for _ in range(n+1)]
    if not sum(w): w[-1]=1
    return [F(x,sum(w)) for x in w]
def close(u,r):
    global mx
    if r is None or u is None: assert r is None and u is None,(u,r);return
    e=max([abs(a-float(b)) for a,b in zip(u[0],r[0])]+[abs(u[1]-float(r[1])),abs(math.exp(u[2])-float(r[2]))]);mx=max(mx,e);assert e<1e-9 and abs(sum(u[0])-1)<1e-9,(u,r)
for _ in range(6000):     # ngẫu nhiên: gồm a,f,g ∈ {0,1}, tập rỗng, đọc lặp, dương mâu thuẫn, quan sát xác suất 0, dài 0–8 lượt
    n=R.randint(1,6);p=prior(n);g=rf();rd=[]
    for _ in range(R.randint(0,8)): A=set(R.sample(range(n),R.randint(0,n)));rd.append((A,rf(),rf(),{j for j in A if R.random()<.25}))
    r=ref(p,rd,g);u=update([float(x) for x in p],[(A,float(a),float(f),Y) for A,a,f,Y in rd],float(g));close(u,r);nN+=1;none+=r is None
    s=rd[:];R.shuffle(s);close(update([float(x) for x in p],[(A,float(a),float(f),Y) for A,a,f,Y in s],float(g)),r)   # bất biến theo thứ tự
print(f'đối chiếu tham chiếu Codex: {nN} quỹ đạo, {none} có xác suất 0, sai số lớn nhất {mx:.1e}')
for _ in range(2000):     # bản nháp (g=1,f=0,mọi lượt hụt) = cùng posterior biên; w_m không đổi thứ tự quyết định
    n=R.randint(2,7);M=R.randint(1,4);p=[[float(x) for x in prior(n,False)] for _ in range(M)];w=[R.random()+.01 for _ in range(M)];w=[x/sum(w) for x in w];d=R.choice([.2,.5,.8,.95]);B=[set(R.sample(range(n),R.randint(1,n))) for _ in range(R.randint(1,8))]
    pi=[sum(a*x[j] for a,x in zip(w,p)) for j in range(n+1)];u=update(pi,[(A,d,0.,set()) for A in B],1.);D=draft(w,p,B,d)[2];assert max(abs(a-b) for a,b in zip(u[0],D))<1e-9
    un=[j for j in range(n) if not any(j in A for A in B)];assert sorted(un,key=lambda j:-pi[j])==sorted(un,key=lambda j:-u[0][j]) or min(abs(pi[i]-pi[j]) for i in un for j in un if i!=j)<1e-9
print('bản nháp ≡ Bayes trên phân phối biên; thứ tự các đoạn chưa đọc không bao giờ đổi khi hụt: 2000 quỹ đạo')
# biến thể sai phải bị bắt: chỉ cập nhật w, không cập nhật p (lỗi cũ)
def sai(w,p,B,d):
    for A in B: Z=[1-d*sum(x[j] for j in A) for x in p];s=sum(a*z for a,z in zip(w,Z));w=[a*z/s for a,z in zip(w,Z)]
    return [sum(a*x[j] for a,x in zip(w,p)) for j in range(len(p[0]))]
p=[[.6,.3,.1],[.1,.2,.7]];assert max(abs(a-b) for a,b in zip(sai([.5,.5],p,[{0},{1}],.5),draft([.5,.5],p,[{0},{1}],.5)[2]))>.02
# ổn định số: 20.000 lượt; so dạng đóng k lần hụt: P(G=1|..)
k=20000;u=update([.5,.3,.2],[({0},.3,.01,set())]*k+[({1},.3,.01,{1})]*3,.9);assert u and all(math.isfinite(x) for x in u[0]) and abs(sum(u[0])-1)<1e-9
k=7;pj,g,a=.6,.7,.4;u=update([pj,.3,.1],[({0},a,0.,set())]*k,g);c=pj*(1-g+g*(1-a)**k);assert abs(u[0][0]-c/(c+.4))<1e-12
v=pj*(1-g*a)**k;print(f'7 lần hụt cùng đoạn: đúng {u[0][0]:.3f}; nếu coi các lần đọc độc lập với d=g·a: {v/(v+.4):.3f} (tự tin loại quá mức)')
assert update([.5,.5,0],[({0,1},.9,0.,{0,1})],1.) is None and ref([F(1,2),F(1,2),F(0)],[({0,1},F(9,10),F(0),{0,1})],F(1)) is None
print('ĐẠT')
