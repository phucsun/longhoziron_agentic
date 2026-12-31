"""Tin O mục 2-4: phản ví dụ và kiểm vét cạn. python3 phanvidu2.py"""
import itertools as I,random
print('A. Thứ tự thời điểm bù (x: agent đặt 1 -> u=x -> y=f(u,x); bù trả x=0)')
ord_=[f for f in I.product((0,1),repeat=4) if (lambda g:abs(g(1,0)-g(0,0))>abs(g(1,1)-g(0,0)))(lambda u,x:f[2*u+x])]
print('  số hàm Boolean mà bù muộn gần đích hơn bù giữa:',len(ord_),'/16; XOR:',[0^0,1^0,1^1])
print('  sớm bất định, giữa là sớm nhất xác định, cuối trội YẾU (hoà khi đích = 1; Codex 91 ghi nhầm là nghiêm ngặt ở cả hai thế giới): f(0,0) trong {0,1}, giữa 2, cuối 0; sai số giữa',[abs(2-z) for z in(0,1)],'cuối',[abs(0-z) for z in(0,1)])
print('  sớm bất định vẫn hơn muộn chắc chắn: ghi 0 sai tối đa',max(abs(0-z) for z in(0,1)),'; bù muộn y=4 sai',[4-z for z in(0,1)])
print('B. Cùng xác định, hậu quả dài hạn đảo: điều khiển p, lưu trữ a,b; 5 đơn sau chép p')
Z=dict(p=0,a=0,b=0);S=dict(p=0,a=1,b=1);T=dict(p=1,a=0,b=0);d=lambda s:sum(s[k]!=Z[k] for k in Z);L=lambda s:d(s)+5*(s['p']!=Z['p'])
print('  sửa 1 ô (p): lệch ngay',d(S),'sau 5 đơn',L(S),'| sửa 2 ô (a,b): lệch ngay',d(T),'sau 5 đơn',L(T),'→ sửa nhiều ô hơn, hại hơn')
print('C. Trội với MỌI trọng số >=0 (Hamming) <=> mọi ô bị đổi đều CHẮC CHẮN đang sai (giá trị hiện tại không thuộc tập đích khả dĩ)')
bad=n=0;st=[]
for K in(1,2):
    for cur in I.product(range(3),repeat=K):
        for x in I.product(range(3),repeat=K):
            for r in(1,2,3):
                for V in I.combinations(list(I.product(range(3),repeat=K)),r):
                    W=[tuple(int(i==j) for i in range(K)) for j in range(K)]     # tia cực của nón trọng số
                    dom=all(sum(w*(a!=z) for w,a,z in zip(ww,x,zz))<=sum(w*(c!=z) for w,c,z in zip(ww,cur,zz)) for ww in W for zz in V)
                    rhs=all(cur[k] not in{z[k] for z in V} for k in range(K) if x[k]!=cur[k]);n+=1;bad+=dom!=rhs
print('  vét cạn',n,'bài, bất đồng',bad)
print('  hệ quả: đích trong {5,7}, hiện tại 9: đổi thành 5 trội theo Hamming; nhưng hiện tại 6 -> 100 cũng "trội" theo Hamming, trong khi sai số tuyệt đối tăng từ 1 lên 93-95')
print('D. Ghép lịch sử từ hai lần chạy đã chứng nhận (hai ô agent). Điều kiện K: mọi (giá trị đọc, giá trị ghi) trong bản ghép đều đã có ở một lần chạy đã chứng nhận')
r=random.Random(0);n=K_=sai=du=thieu=0
for _ in range(60000):
    m=r.randint(2,4);J=range(2,m+2)
    rd={j:sorted(r.sample(range(j),r.randint(1,min(2,j)))) for j in J};f={j:{q:r.randint(0,1) for q in I.product((0,1),repeat=len(rd[j]))} for j in J}
    def run(x,F=f):
        s=list(x)
        for j in J:s.append(F[j][tuple(s[k] for k in rd[j])])
        return s
    i1,i2=r.sample(list(I.product((0,1),repeat=2)),2);R=[run(i1),run(i2)];mix=[R[r.randint(0,1)][k] for k in range(m+2)]
    if mix in R:continue
    q={j:tuple(mix[k] for k in rd[j]) for j in J};seen={j:{tuple(z[k] for k in rd[j]):z[j] for z in R} for j in J}
    k_=all(seen[j].get(q[j])==mix[j] for j in J);real=run(mix[:2])==mix;n+=1;K_+=k_;sai+=k_ and not real
    if real and not k_:
        du+=1;ok=0      # tìm cơ chế khác khớp cả hai lần chạy mà bản ghép không còn là thực thi
        for j in J:
            if q[j] not in seen[j]:g={a:dict(b) for a,b in f.items()};g[j][q[j]]^=1;ok|=run(i1,g)==R[0] and run(i2,g)==R[1] and run(mix[:2],g)!=mix
        thieu+=not ok
print(f'  {n} bản ghép mới; thoả K {K_}, trong đó không phải thực thi {sai} (K đủ); là thực thi dù không thoả K {du}, trong đó không dựng được cơ chế phản chứng {thieu} (K cần khi phải đúng với mọi cơ chế khớp hai lần chạy)')
