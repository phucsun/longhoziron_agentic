"""Phân tích PREM-1 theo CRITERIA_PREM1.md (viết trước khi có nhãn). python3 -I an.py"""
import sys,os,json,re,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import prem
H=prem.H;M=json.load(open(f'{H}/mau.json'));PI={'true':13389/80036,'false':66647/80036}
nz=lambda s:' '.join(re.sub(r'\\[nt]',' ',str(s)).lower().split())
def cmd(a):b=re.findall(r'```[^\n]*\n(.*?)```',a,re.S);return nz(b[-1] if b else a)
EDIT=re.compile(r'^(edit |create |sed -i|cat .*>|echo .*>|rm |mv |cp |git (apply|checkout|stash|reset))')
def one(i,js):
    h,S=prem.steps(prem.row(i)['trajectory']);n=len(S);full=nz('\n'.join(h)+'\n'.join(a+'\n'+o for a,o in S));c=[cmd(a) for a,_ in S]
    loop={k+1 for k in range(n) if c[:k].count(c[k])>=2};ctx=len(''.join(h));w=[]
    for a,o in S:w.append(ctx);ctx+=len(a)+len(o)
    R=dict(i=i,n=n,cost=sum(w),bad=0,noq=0,D=0,P=[],chac=set(),rong=set(),loop=loop,w=w,edit=set(),lat=dict(ngay=set(),muon=set(),chua=set()))
    for p in js['premises']:
        if p['type']=='D':R['D']+=1;continue
        q=nz(p.get('false_quote') or '')
        if len(q)<15 or q not in full:R['bad']+=1;continue
        ok=lambda L:{int(x) for x in (L or []) if 1<=int(x)<=n}
        s=ok(p.get('w_sure'));g=ok(p.get('w_wide'))|s;r=nz(p.get('reason_quote') or '')
        if not r or r not in full:R['noq']+=1;s=set()
        R['P'].append((s,g));R['chac']|=s;R['rong']|=g;a=p['a'];d=p.get('d')
        R['lat']['chua' if d is None else 'ngay' if d-a<=1 else 'muon']|=g
        if isinstance(a,int) and 1<=a<=n and EDIT.match(c[a-1]):R['edit']|=g
    for k,j in(('chac',0),('rong',1)):
        W=R[k]-loop;R['net_'+k]=max(0,len(W)-sum(bool(p[j]-loop) for p in R['P']))
    return R
def f(Z,num,den):
    a=b=0
    for t in PI:
        z=[x for x in Z if x['t']==t]
        if not z:continue
        a+=PI[t]*sum(num(x) for x in z)/len(z);b+=PI[t]*sum(den(x) for x in z)/len(z)
    return 100*a/b
n_=lambda x:x['n'];K={'chac':lambda x:len(x['chac']),'rong':lambda x:len(x['rong']),'chac_rong(ròng)':lambda x:x['net_chac'],'rong_rong(ròng)':lambda x:x['net_rong'],'lặp trong rong':lambda x:len(x['rong']&x['loop']),'lặp cả vết':lambda x:len(x['loop']),'rong sau SỬA tệp':lambda x:len(x['edit']),'lộ ngay':lambda x:len(x['lat']['ngay']),'lộ muộn':lambda x:len(x['lat']['muon']),'chưa lộ':lambda x:len(x['lat']['chua'])}
A={}
for b in('claude','codex'):
    J={(z:=json.loads(l))['i']:z for l in open(f'{H}/nhan_{b}.jsonl')};Z=[one(i,J[i]['js'])|dict(t=t,g=J[i]['js'].get('solved_guess')) for t in('true','false') for i in M[t] if i in J];A[b]=Z
    print(f"== {b} | vết {len(Z)} | mục S/R {sum(len(x['P']) for x in Z)}, D {sum(x['D'] for x in Z)}, trích sai bị loại {sum(x['bad'] for x in Z)}, thiếu lý do {sum(x['noq'] for x in Z)} | vết có lỗi {sum(bool(x['P']) for x in Z)} | đoán đúng target {sum(x['g']==(x['t']=='true') for x in Z)} | gọi công cụ {sum(J[i]['tool'] for i in J)}")
    r=random.Random(47)
    for k,g in K.items():
        B=sorted(f([y for t in PI for y in r.choices([x for x in Z if x['t']==t],k=sum(x['t']==t for x in Z))],g,n_) for _ in range(1000));L=[f([x for x in Z if x is not y],g,n_) for y in Z]
        print(f"{k:18s} {f(Z,g,n_):5.1f}% [{B[25]:.0f};{B[975]:.0f}] bỏ-một {min(L):.1f}–{max(L):.1f}")
    for k in('chac','rong'):print('ngữ cảnh',k,round(f(Z,lambda x:sum(x['w'][s-1] for s in x[k]),lambda x:x['cost']),1))
    print([(x['i'],x['t'][0],x['n'],len(x['chac']),len(x['rong']),x['net_rong'],len(x['loop'])) for x in Z])
X={x['i']:x for x in A['claude']};Y={x['i']:x for x in A['codex']};C=X.keys()&Y.keys()
i_=sum(len(X[k]['rong']&Y[k]['rong']) for k in C);u=sum(len(X[k]['rong']|Y[k]['rong']) for k in C);print('đồng thuận bước W_rong (Jaccard)',round(i_/max(1,u),2),'| cùng có/không lỗi',sum(bool(X[k]['P'])==bool(Y[k]['P']) for k in C),'/',len(C))
