"""Chẩn đoán: thay bộ ước lượng s bằng oracle (nhãn vàng). Không dùng trong phương pháp. python3 orc.py FILE"""
import sys,io,contextlib,random
with contextlib.redirect_stdout(io.StringIO()):
    import filt as Fm,why
R=Fm.R;K=Fm.K;k='loc';A=R.A;need=why.need;V=R.V;ms={q:v[0]['miss'] for q,v in V.items()}
def cung(x): a=(x['id'],x['t']);b=(x['id'],x['t']-1);return need.get(a)==need.get(b)   # hai vòng đều đã đủ bằng chứng cũng tính là cùng
def chay(ten,s,nhan=lambda x:1.):
    for q in range(5):
        te=[x for x in A if R.fo[x['id']]==q];d,p,_=P[q]
        for x in sorted(te,key=lambda x:x['t']):
            x['dd']=K.P(d,[x[k]]);x['p0']=K.P(p,[x[k]]);z=x['pre']
            if z is None: x['F']=1.
            else: u=s(x);x['F']=u+(1-u)*z['F']*(1-z['dd'])
            R.pr[ten,id(x)]=x['p0']*x['F']*nhan(x)
P=[Fm.fit([x for x in A if R.fo[x['id']]!=q],'LS') for q in range(5)]
chay('ls',lambda x:1-x['J']);chay('or',lambda x:0. if cung(x) else 1.);chay('du',lambda x:1.,lambda x:1. if x['miss'] else 1e-6);chay('du+ls',lambda x:1-x['J'],lambda x:1. if x['miss'] else 1e-6)
hy={q for q,v in V.items() if any(x['det'] for x in v)};chay('vv',lambda x:1.,lambda x:1. if (x['id'],x['t']) in hy else 1e-6)
for f in(.8,.6,.4): chay(f'o{f}',lambda x,f=f:f if cung(x) else 1.);chay(f'q{f}',lambda x,f=f:1-(1-f)*x['J'])
c0=R.duong(R.ids,'f0');r=random.Random(0);S=[r.choices(R.ids,k=len(R.ids)) for _ in range(200)]
for f,n in(('f0','quên hẳn'),('ls','lọc, s từ độ giống từ ngữ'),('or','lọc, ORACLE nhu cầu đổi'),*[(f'o{f}',f'lọc, ORACLE nhu cầu, phạt sàn {f}') for f in(.8,.6,.4)],*[(f'q{f}',f'lọc, độ giống từ ngữ, sàn {f}') for f in(.8,.6,.4)],('du','quên + ORACLE đã đủ bằng chứng'),('du+ls','lọc + ORACLE đã đủ bằng chứng'),('vv','ORACLE vòng nào đọc cũng vô ích')):
    c=R.duong(R.ids,f);z=sorted(100*(sum(R.duong(s,f))/sum(R.duong(s,'f0'))-1) for s in S);print(f'{n:36s}',[round(c[j],2) for j in(0,5,7,9)],'%+.1f%% [%+.1f;%+.1f]'%(100*(sum(c)/sum(c0)-1),z[5],z[-5]))

# vì sao: cùng nhu cầu, chunk vừa im lặng, đọc lại có trúng không, theo độ giống truy vấn
from collections import defaultdict
H=defaultdict(lambda:[0,0,0.])
for x in A:
    if x['t'] and x['miss'] and x['y'] and not x['pre']['non']: h=H['cùng nhu cầu' if cung(x) else 'khác nhu cầu','giống ≥0,4' if x['J']>=.4 else 'giống <0,4'];h[0]+=x['det'];h[1]+=1;h[2]+=x[k]
for q,h in sorted(H.items()): print(q,f'chunk chứa đoạn thiếu, vòng trước im lặng: nay trúng {h[0]}/{h[1]}, điểm BM25 TB {h[2]/h[1]:.2f}')
