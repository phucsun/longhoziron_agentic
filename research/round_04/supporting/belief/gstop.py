"""Bản sửa G: P(đọc chunk này còn cho đoạn mới cần | điểm sau sổ, tín hiệu cấp vòng), khớp GỘP một logit (không nhân m·u). python3 gstop.py obs_140_256.json obs_0_140.json (carry2 đọc argv khi import)
Khớp 0–140, đo 140–256 (tập này ĐÃ MỞ: chỉ là phát triển, không phải xác nhận). Oracle dùng cùng nền M0. Đặc trưng chỉ lấy từ vòng trước và truy vấn hiện tại.
(1) đường: ngưỡng quét trên tập đo; (2) triển khai: ngưỡng chọn trên tập khớp để giữ 97% vòng trúng, rồi áp nguyên sang tập đo."""
import json,math,random,bisect
from collections import defaultdict
import carry2 as K,sys
from why_lib import tk
from carry_fit import logit
def nap(f):
    X=json.load(open(f))['CH'];V=defaultdict(list)
    for x in X:V[x['id'],x['t']].append(x)
    for (i,t),v in V.items():
        q=tk(v[0]['q']);J=[K.jac(tk(V[i,s][0]['q']),q) for s in range(t)];s=max(J,default=0);n=min(t,8)/8;c=min(sum(z['non'] for z in V[i,t-1]),3)/3 if t else 0;m=max(x['loc'] for x in v);im=float(t>0 and c==0)
        for x in v:
            l=x['loc'];x['f']={'M0 chỉ điểm sau sổ':[l],'+ số vòng':[l,n],'+ độ giống truy vấn cũ':[l,s],'+ số vòng, độ giống':[l,n,s],'G đủ (thêm có tin vòng trước, điểm max)':[l,n,s,c,im,m]};x['s']=s
    return V
def thr(V,p,r):
    B=sorted((max(p[id(x)] for x in v if x['det']) for v in V.values() if any(x['det'] for x in v)),reverse=True);return B[math.ceil(r*len(B))-1]
def dem(V,I,p,th):
    n=c=h=t=0
    for i in I:
        for v in I2[i]:
            n+=1;t+=any(x['det'] for x in v)
            for x in v:c+=p[id(x)]>=th
            h+=any(x['det'] and p[id(x)]>=th for x in v)
    return c/n,100*h/t
def duong(I,p):
    P=[v for i in I for v in I2[i]];B=sorted((b for v in P if (b:=max((p[id(x)] for x in v if x['det']),default=None)) is not None),reverse=True);C=sorted(-p[id(x)] for v in P for x in v)
    return sum(bisect.bisect_right(C,-B[math.ceil(r/100*len(B))-1]) for r in range(90,100))/10/len(P)
def ci(z):z=sorted(z);return z[len(z)//40],z[-len(z)//40]
if __name__=='__main__':
    a,b=(nap(f'obs_{x}.json') for x in('0_140','140_256'))
    for ten,TR,TE in(('khớp 0–140 → đo 140–256',a,b),('khớp 140–256 → đo 0–140',b,a)):
        A=[x for v in TR.values() for x in v];I2=defaultdict(list)
        for (i,_),v in TE.items():I2[i].append(v)
        ids=list(I2);r=random.Random(0);S=[r.choices(ids,k=len(ids)) for _ in range(400)];pr={};th={}
        for f in A[0]['f']:
            w=logit([x['f'][f] for x in A],[x['det'] for x in A],it=1500);g={id(x):K.P(w,x['f'][f]) for V in(TR,TE) for v in V.values() for x in v};pr[f]=g;th[f]=thr(TR,g,.97)
        z0=pr['M0 chỉ điểm sau sổ']
        g={}
        for V in(TR,TE):
            for v in V.values():
                for x in v:g[id(x)]=z0[id(x)]*(1e-6 if x['s']>=.8 else 1)
        pr['mốc: bỏ vòng khi truy vấn lặp (≥0,8)']=g;th['mốc: bỏ vòng khi truy vấn lặp (≥0,8)']=thr(TR,g,.97)
        for n,fn in(('ORACLE đã đủ bằng chứng',lambda v:v[0]['miss']),('ORACLE vòng vô ích',lambda v:any(x['det'] for x in v))):
            g={}
            for V in(TR,TE):
                for v in V.values():
                    u=fn(v)
                    for x in v:g[id(x)]=z0[id(x)]*(1 if u else 1e-6)
            pr[n]=g;th[n]=thr(TR,g,.97)
        print(f'\n## {ten}: {len(TE)} vòng, {len(ids)} câu');d0=[duong(s,z0) for s in S];c0=duong(ids,z0);e0=[dem(TE,s,z0,th['M0 chỉ điểm sau sổ']) for s in S];E0=dem(TE,ids,z0,th['M0 chỉ điểm sau sổ'])
        for f,p in pr.items():
            c=duong(ids,p);k=ci([100*(duong(s,p)/y-1) for s,y in zip(S,d0)]);e=dem(TE,ids,p,th[f]);q=[dem(TE,s,p,th[f]) for s in S];u=ci([100*(x[0]/y[0]-1) for x,y in zip(q,e0)]);h=ci([x[1]-y[1] for x,y in zip(q,e0)])
            print(f'  {f:42s} đường {100*(c/c0-1):+6.1f}% [{k[0]:+.1f};{k[1]:+.1f}] | triển khai {e[0]:.2f} chunk, giữ {e[1]:.1f}% | chunk {100*(e[0]/E0[0]-1):+.1f}% [{u[0]:+.1f};{u[1]:+.1f}], giữ {e[1]-E0[1]:+.1f} [{h[0]:+.1f};{h[1]:+.1f}]')
