"""Belief mang qua các truy vấn có giá trị quyết định không? Dữ liệu obs_LO_HI.json. Chỉ xét vòng ≥2 còn thiếu đoạn vàng.
Đích: det = đọc chunk c với truy vấn hiện tại thì trích được đoạn còn thiếu (kết cục THẬT đã ghi trong log).
Chính sách xếp thứ tự 4 chunk; khớp tham số trên fold khác, chia theo câu. python3 carry.py FILE [FILE_HUAN_LUYEN]"""
import json,sys,random,math
from collections import defaultdict
A=json.load(open(sys.argv[1]))['CH'];TR=json.load(open(sys.argv[2]))['CH'] if len(sys.argv)>2 else None
def logit(X,Y,it=400,lr=1.,l2=.002):
    w=[0]*(len(X[0])+1);n=len(X)
    for _ in range(it):
        g=[0]*len(w)
        for x,y in zip(X,Y):
            d=1/(1+math.exp(-max(-30,min(30,w[0]+sum(a*b for a,b in zip(w[1:],x))))))-y;g[0]+=d
            for i,a in enumerate(x): g[i+1]+=d*a
        w=[a-lr*(b/n+(l2*a if i else 0)) for i,(a,b) in enumerate(zip(w,g))]
    return w
F={'BM25, quên lịch sử (khởi tạo lại)':lambda x:[x['bm']],'BM25 + số lần im lặng + số lần có tin':lambda x:[x['bm'],min(x['sil'],3)/3,min(x['hist'],3)/3],'chỉ lịch sử':lambda x:[min(x['sil'],3)/3,min(x['hist'],3)/3]}
ids=sorted({x['id'] for x in A});random.Random(0).shuffle(ids);fold={i:k%5 for k,i in enumerate(ids)};pr={}
for n,f in F.items():
    for k in range(5):
        tr=TR or [x for x in A if fold[x['id']]!=k];w=logit([f(x) for x in tr],[x['det'] for x in tr])
        if n.startswith('BM25 +') and k==0: print('hệ số (chặn, bm, im lặng, có tin):',[round(a,2) for a in w])
        for x in A:
            if fold[x['id']]==k: s=w[0]+sum(a*b for a,b in zip(w[1:],f(x)));pr[n,x['id'],x['t'],x['c']]=1/(1+math.exp(-s))
R=defaultdict(list)
for x in A:
    if x['t']>0: R[x['id'],x['t']].append(x)
R={k:v for k,v in R.items() if any(x['det'] for x in v)}
rule={**{n:(lambda x,n=n:pr[n,x['id'],x['t'],x['c']]) for n in F},
 'coi reader hoàn hảo: chunk từng im lặng xếp cuối':lambda x:(x['sil']==0,x['bm']),'nhân (1−0,5) mỗi lần im lặng':lambda x:x['bm']*.5**x['sil'],'BM25 thô, không sổ nguồn':lambda x:x['tho'],'ngẫu nhiên':None}
BB={(x['id'],x['t'],x['c']):x['bm'] for x in A};QQ={}
for f in sys.argv[1:2]:
    for y in json.load(open(f))['G']: QQ[y['id'],y['t']]=set(y['q'].lower().split())
def lui(x,kieu):   # Bayes: tiên nghiệm theo truy vấn hiện tại × Π(1 − d(truy vấn cũ s, chunk)) trên các lần chunk IM LẶNG hoặc không ra đoạn cần; d khớp ngoài fold
    i,t,c=x['id'],x['t'],x['c'];p=pr[N0,i,t,c];o=p
    for s in range(t):
        if (i,s,c) not in pr0: continue
        d=pr0[i,s,c];w=1 if kieu=='du' else len(QQ[i,s]&QQ[i,t])/len(QQ[i,s]|QQ[i,t]);o*=1-w*d
    return o
N0='BM25, quên lịch sử (khởi tạo lại)';pr0={(i,t,c):v for (n,i,t,c),v in pr.items() if n==N0}
rule['Bayes, d theo truy vấn cũ, giữ nguyên bằng chứng âm']=lambda x:lui(x,'du')
rule['Bayes, d theo truy vấn cũ × độ giống truy vấn']=lambda x:lui(x,'gi')
def first(v,s):   # số chunk phải đọc tới khi trúng; hoà điểm lấy trung bình
    if s is None: m=sum(x['det'] for x in v);return (len(v)+1)/(m+1)
    b=max(s(x) for x in v if x['det']);hi=sum(s(x)>b for x in v);eq=[x for x in v if s(x)==b];return hi+(len(eq)+1)/(sum(x['det'] for x in eq)+1)
base={k:first(v,rule['BM25, quên lịch sử (khởi tạo lại)']) for k,v in R.items()};print(f'{len(R)} vòng ≥2 mà đọc đúng chunk thì trúng, {len({k[0] for k in R})} câu')
for n,s in rule.items():
    d={k:first(v,s) for k,v in R.items()};g=defaultdict(list)
    for k in R: g[k[0]].append(d[k]-base[k])
    K=list(g);r=random.Random(0);b=sorted((lambda z:sum(z)/len(z))([a for i in r.choices(K,k=len(K)) for a in g[i]]) for _ in range(3000));print(f'{n:52s} số chunk tới khi trúng {sum(d.values())/len(d):.3f} | chênh so quên lịch sử {sum(d[k]-base[k] for k in R)/len(R):+.3f} [{b[75]:+.3f};{b[-75]:+.3f}]')

# đọc thích nghi (ngưỡng xác suất đã khớp) so với luôn đọc k chunk đầu, ở cùng số chunk TB; mọi vòng còn thiếu đoạn vàng
V=defaultdict(list)
for x in A: V[x['id'],x['t']].append(x)
n0='BM25, quên lịch sử (khởi tạo lại)';tot=sum(any(x['det'] for x in v) for v in V.values());print(f'\n{len(V)} vòng còn thiếu, {tot} vòng có thể trúng')
def ev(sel): return sum(len(sel(v)) for v in V.values())/len(V),100*sum(any(x['det'] for x in sel(v)) for v in V.values())/tot
for k in(1,2,3): print(f'  cố định {k} chunk: TB {ev(lambda v:sorted(v,key=lambda x:-x["bm"])[:k])[0]:.2f} chunk, giữ {ev(lambda v:sorted(v,key=lambda x:-x["bm"])[:k])[1]:.1f}%')
for th in(.7,.5,.4,.3,.2,.1,.05): c1=ev(lambda v:[x for x in v if pr[n0,x['id'],x['t'],x['c']]>=th]);print(f'  thích nghi, đọc khi p ≥ {th}: TB {c1[0]:.2f} chunk, giữ {c1[1]:.1f}%')
B=defaultdict(list)
for x in A: p=pr[n0,x['id'],x['t'],x['c']];B[min(int(p*5),4)].append((p,x['det']))
print('hiệu chuẩn (p dự đoán → thật):',[(round(sum(a for a,_ in v)/len(v),2),round(sum(b for _,b in v)/len(v),2),len(v)) for _,v in sorted(B.items())])
