import os,random,io,contextlib
os.environ['FAKE']='1'
import recov as R
assert R.rrf([0,1,2],[2,0,1])[0]==0 and R.inter([0,1,2],[0,2,1],[2,1,0])==[0,2,1]
P=['the cat sat on a mat','dogs run in parks','quantum field theory notes','opera house in Dresden','red apples and pears','blue sky','green sea']
R.FAKE_EMB=lambda b:[[1.0,0.0] if ('Dresden' in x or 'Semperoper' in x) else [0.0,1.0] for x in b]
r,f=R.ranks('Who visited Semperoper?','opera',P);assert r['D'][0]==3 and r['X'][0]==3 and all(sorted(v)==list(range(7)) for v in r.values()),r      # mọi hành động là một hoán vị đủ
assert r['CAS'].index(3)<=2
# truy vấn phải mang chỉ dẫn, đoạn thì không
assert any(k.startswith('Instruct:') for k in R.E_) and P[3] in R.E_
rn=random.Random(1)
def mk(kind,n=300):
    O=[]
    for i in range(n):
        z=rn.random()<.5;s=dict(gap=float(z)+rn.gauss(0,.1),max=0,phuq=0,dgap=0,dmax=0,chung=0,dai=0)
        if kind=='dudoan': b,d=(0 if z else 99),(99 if z else 0)
        elif kind=='nhieu': b,d=((0,99) if rn.random()<.5 else (99,0))     # bổ trợ thật nhưng không đoán được
        else: b,d=0,(0 if z else 99)                                          # một hành động luôn trội
        O.append(dict(tap='wiki',id=i,nhom=i//2,f=s,r=dict(B=b,X=b,D=d,H=99,XD=99,CAS=99)))
    return O
def out(X):
    s=io.StringIO()
    for x in X: x['r']['B']=max(x['r']['B'],0)
    fx,po,ch=R.policy(X,20);o=[int(any(v<20 for v in x['r'].values())) for x in X];return R.boot(X,[a-b for a,b in zip(o,fx)]),R.boot(X,[a-b for a,b in zip(po,fx)])
h,g=out(mk('dudoan'));assert h[0]>40 and g[0]>40 and g[1]>0,(h,g)
h,g=out(mk('nhieu'));assert h[0]>35 and g[1]<=0,(h,g)          # oracle lớn, chính sách không lấy được => không được ĐẠT
h,g=out(mk('troi'));assert h[0]==0 and abs(g[0])<1e-9,(h,g)
X=mk('dudoan');F=R.folds(X);assert sum(len(a) for a in F)==len({x['nhom'] for x in X}) and not F[0]&F[1]     # không rò nhóm giữa các phần
W=R.wiki();assert 100<len(W)<=140 and 'novel' not in R.EXPW and all(w['g'] and max(w['g'])<len(w['P']) for w in W);I=R.nap();assert len(I)==58 and os.getcwd()==R.H
assert R.rrf([],[2,1])==[2,1] and R.inter([],[1],[2,1,0])==[1,2,0]
r,f=R.ranks('zzz','qqq',P);assert r['H']==r['D'] and r['CAS']==r['D'] and r['B']!=list(range(7)),r     # không khớp từ nào: phép lai = dense, B không theo thứ tự tài liệu
assert R.duda(mk('troi'),20)[0]==0 and R.duda(mk('nhieu'),20)[0]>35
assert R.xet((4,0,15),(0,0,0),99,5)=='chưa kết luận' and R.xet((3,1,6),(0,0,0),99,4)=='dư địa nhỏ' and R.xet((3,1,6),(0,0,0),5,4).startswith('CHỈ SÀNG') and 'ĐẠT' in R.xet((12,6,18),(5,1,9),99,14) and 'KHÔNG' in R.xet((12,6,18),(5,1,9),99,20) and 'tập lớn hơn' in R.xet((12,6,18),(5,1,9),5,14) and 'KHÔNG' in R.xet((12,6,18),(5,-1,9),99,14)
D=dict(time={},rows=mk('dudoan',80)+[dict(x,tap='nolima',nhom=i%5,doc=1,tra=dict(D=1,H=1,CAS=0)) for i,x in enumerate(mk('troi',60))]);z=io.StringIO()
with contextlib.redirect_stdout(z): R.an(D)
z=z.getvalue();assert 'TỔNG HỢP' in z and z.count('CHỈ SÀNG LỌC')>=1,z
assert R.xet((4,0,15),(0,0,0),5,5)=='CHỈ SÀNG LỌC (ít nhóm): lưng chừng'
ok=[dict(tap='nolima',id=1,nhom='a',r=dict.fromkeys(R.ACT,0)),dict(tap='wiki',id='w',nhom='w',q='x',vang=[1,9],hang=dict(B=[1,2,3,4,5]),r=dict.fromkeys(R.ACT,0)),dict(tap='wiki',id='w',nhom='w',q='y',vang=[9],hang=dict(B=[1,2,3,4,5]),r=dict.fromkeys(R.ACT,0))];R.du(ok,{(1,'a')},{'w':dict(id='w',Q=['x','y'],g={1,9})})
for bad in([ok[0],ok[1]|dict(nhom='z'),ok[2]],ok[:1],ok[:2],[ok[0],ok[2]],ok+ok[1:],[ok[0]|dict(nhom='b')]+ok[1:],[ok[0],ok[1]|dict(r={'B':0}),ok[2]]):
    try: R.du(bad,{(1,'a')},{'w':dict(id='w',Q=['x','y'],g={1,9})});raise RuntimeError('không bắt được dữ liệu hỏng')
    except SystemExit: pass
print('ĐẠT',len(W),'câu wiki')
