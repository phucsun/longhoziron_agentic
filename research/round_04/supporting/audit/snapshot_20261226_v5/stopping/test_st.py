"""Test ST-1 không cần GPU: prompt trùng E2; phát lại với model giả, làm tiếp, cache; bộ phân tích trên dữ liệu có đáp án biết trước."""
import json,os,random,tempfile,sys,io,contextlib
import replay as R,an_st as A
import e2_prompt_check as K
K.check(R);assert A.acc_at([(0,0),(1,.2),(2,1),(2,.5),(3,.4)],[1,2,3,4])==[.5,1,1,None];_s=[dict(c=10,e=1,j=2,y=0)]*3;assert [A.cost(_s,1,p) for p in((0,0),(1,0),(0,1),(1,1))]==[21,22,25,26];assert R.dec('x\nDecision: STOP')=='STOP' and R.dec('Decision: **CONTINUE**')=='CONTINUE' and R.dec('stop') is None
n=[0]
def fake(p,mx):n[0]+=1;assert '# Evidence' in p;return dict(response='<answer>Tokyo</answer>\nDecision: STOP',prompt_eval_count=len(p)//4,eval_count=5,done_reason='stop')
with tempfile.TemporaryDirectory() as d:
    with contextlib.redirect_stdout(io.StringIO()):
     for a in 'EJP':
        o=f'{d}/{a}';c=f'{d}/c{a}';R.main(a,0,6,raw=fake,out=o,cf=c);x=[json.loads(l) for l in open(o)];k=n[0];R.main(a,0,6,raw=fake,out=o,cf=c);assert n[0]==k and len(open(o).readlines())==len(x);O=json.load(open(R.H+'/rounds.json'))[:6];assert len(x)==sum(len(q['R']) for q in O)
def gia(kind,N=300,seed=0):   # mỗi vòng tìm thấy với xs d nếu có; y=1 khi đã thấy
    r=random.Random(seed);S={}
    for i in range(N):
        g=r.random()<.5;p,d=(.95,.5) if (kind=='nhu nhau' or g) else (.1,.5);has=r.random()<p;y=0;s=[];dry=0;sig=float(g) if kind=='co tin hieu' else r.random()
        for t in range(16):
            if has and not y and r.random()<d:y=1;dry=0
            else:dry+=1
            s.append(dict(y=y,c=1000,e=5,j=5,dec=None,dry=dry,same=0,x=[1.,min(t,8)/8,min(dry,4)/4,float(y),sig,sig*min(dry,4)/4]))
        S[i]=s
    return S
L=[k/1000 for k in(0,.002,.005,.01,.02,.03,.05,.08,.12,.2)];K0=('SB đáng đọc không','S0 trần vòng');K1=('SB đáng đọc không','SA đủ chưa')
a=A.compare(gia('nhu nhau'),L,200,False);b=A.compare(gia('co tin hieu'),L,200,False);
print('mọi câu như nhau: B−trần %+.1f [%+.1f;%+.1f], B−A %+.1f [%+.1f;%+.1f]'%(*a[K0],*a[K1]));print('có tín hiệu phục hồi: B−trần %+.1f [%+.1f;%+.1f], B−A %+.1f [%+.1f;%+.1f]'%(*b[K0],*b[K1]))
assert b[K0][1]>0 and b[K1][1]>0,'đối chứng dương hỏng'
# đối chứng âm: đặc trưng chỉ có số vòng + nhiễu -> không được thắng trần cố định
S=gia('nhu nhau',500,1);r=random.Random(2)
for s in S.values():
    for z in s:z['x']=z['x'][:2]+[z['x'][1]**2]+[r.random() for _ in range(4)]
c=A.compare(S,L,200,False);print('chỉ có nhiễu: B−trần %+.1f [%+.1f;%+.1f]'%c[K0]);assert c[K0][0]<1 and c[K0][1]<=0
# suy biến: đúng/sai không đổi theo vòng -> mọi luật ngang nhau, không có lợi giả
d=A.compare({i:[dict(z,y=1) for z in s] for i,s in S.items()},[0.1/1000],20,False);assert all(abs(x)<1e-9 for v in d.values() for x in v)
assert A.verdict({K0:(3,1,5),('SB đáng đọc không','S1 đếm hụt'):(3,1,5),('SB đáng đọc không','S2 đáp án lặp'):(3,1,5),('SB đáng đọc không','S3 LLM bảo đủ'):(3,1,5),K1:(0,-1,1)})==('ĐI TIẾP','tương đương trong ±2 điểm');print('ĐẠT')
