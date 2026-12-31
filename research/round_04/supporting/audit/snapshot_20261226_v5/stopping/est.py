"""Vì sao bộ ước lượng dừng đầu tiên yếu? Các phép thử rẻ tách H1–H9. python3 est.py
Đại lượng: chunk/vòng TB để giữ 90–99% vòng trúng (đường), chênh % so với nền chỉ-điểm khớp CÙNG cách chia. Tất cả là thăm dò trên 256 câu đã mở."""
import json,math,random,bisect,re
from collections import defaultdict
from multiprocessing import Pool
SW=set('the a an of in on for and or to is was were who what when where which did do does by with from as at his her their film movie'.split())
tk=lambda q:{w for w in re.findall(r"\w+",q.lower()) if w not in SW}
jac=lambda a,b:len(a&b)/max(1,len(a|b));sg=lambda s:1/(1+math.exp(-max(-30,min(30,s))))
E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};RO={o['id']:o for o in json.load(open('rounds.json'))}
V=defaultdict(list)
for f in('0_140','140_256'):
    for x in json.load(open(f'../belief/obs_{f}.json'))['CH']: x['h']=f;V[x['id'],x['t']].append(x)
def feats():
    for (i,t),v in V.items():
        q=tk(v[0]['q']);old=[tk(V[i,s][0]['q']) for s in range(t)];s=max([jac(o,q) for o in old],default=0);Rn=E[i]['A']['rounds'];led=' '.join(str(d.get('evidence'))+' '+str(d.get('answer')) for r in Rn[:t] for d in r['found'].values());L=tk(led);Q=tk(E[i]['q']);r=RO[i]['R'][t];m=max(x['loc'] for x in v)
        c=min(sum(z['non'] for z in V[i,t-1]),3)/3 if t else 0
        for x in v:
            l=x['loc'];n=min(t,8)/8
            x['F']=dict(M0=[l],G=[l,n,s,c,float(t>0 and c==0),m],SO=[l,min(r['nled'],8)/8,float(r['top_in']),x['tho']-l,m],VB=[l,len(q&L)/max(1,len(q)),len(Q&L)/max(1,len(Q)),len(q-L-Q)/max(1,len(q))])
            x['F']['HET']=x['F']['G']+x['F']['SO'][1:4]+x['F']['VB'][1:]
def newton(X,Y,l2=2.,it=9):
    X=[[1.]+list(x) for x in X];d=len(X[0]);w=[0.]*d
    for _ in range(it):
        g=[0.]*d;H=[[0.]*d for _ in range(d)]
        for x,y in zip(X,Y):
            p=sg(sum(a*b for a,b in zip(w,x)));e=p-y;k=p*(1-p)
            for a in range(d):
                g[a]+=e*x[a];kx=k*x[a];Ha=H[a]
                for b in range(a+1): Ha[b]+=kx*x[b]
        for a in range(d):
            for b in range(a): H[b][a]=H[a][b]
            H[a][a]+=(l2 if a else 1e-6);g[a]+=l2*w[a] if a else 0
        M=[H[a]+[g[a]] for a in range(d)]
        for a in range(d):
            p=max(range(a,d),key=lambda r:abs(M[r][a]));M[a],M[p]=M[p],M[a]
            for r in range(d):
                if r!=a: f=M[r][a]/M[a][a];M[r]=[u-f*z for u,z in zip(M[r],M[a])]
        w=[w[a]-M[a][d]/M[a][a] for a in range(d)]
    return lambda x:sg(w[0]+sum(a*b for a,b in zip(w[1:],x)))
def gbdt(X,Y,T=60,lr=.15,nb=12,mn=25):   # cây sâu 2, bin theo phân vị
    d=len(X[0]);cut=[]
    for j in range(d): z=sorted(x[j] for x in X);cut.append(sorted({z[len(z)*b//nb] for b in range(1,nb)}))
    B=[[bisect.bisect_right(cut[j],x[j]) for j in range(d)] for x in X];p0=sum(Y)/len(Y);b0=math.log(p0/(1-p0));S=[b0]*len(X);tr=[]
    def best(I,g,h):
        G=sum(g[i] for i in I);Hh=sum(h[i] for i in I);be=(1e-9,None)
        for j in range(d):
            a=[0.]*(nb+1);b=[0.]*(nb+1);c=[0]*(nb+1)
            for i in I: k=B[i][j];a[k]+=g[i];b[k]+=h[i];c[k]+=1
            x=y=0.;n=0
            for k in range(nb):
                x+=a[k];y+=b[k];n+=c[k]
                if n<mn or len(I)-n<mn: continue
                ga=x*x/(y+1)+(G-x)**2/(Hh-y+1)-G*G/(Hh+1)
                if ga>be[0]: be=(ga,(j,k))
        return be[1]
    for _ in range(T):
        P=[sg(s) for s in S];g=[y-p for y,p in zip(Y,P)];h=[p*(1-p) for p in P];I=range(len(X));r=best(list(I),g,h)
        if not r: break
        nd=[];
        for si in(0,1):
            J=[i for i in I if (B[i][r[0]]>r[1])==si];q=best(J,g,h);lv=[]
            for K in ([J] if not q else [[i for i in J if (B[i][q[0]]>q[1])==u] for u in(0,1)]):
                v=lr*sum(g[i] for i in K)/(sum(h[i] for i in K)+1);lv.append(v)
                for i in K:S[i]+=v
            nd.append((q,lv))
        tr.append((r,nd))
    def f(x):
        b=[bisect.bisect_right(cut[j],x[j]) for j in range(d)];s=b0
        for r,nd in tr: q,lv=nd[b[r[0]]>r[1]];s+=lv[0] if not q else lv[b[q[0]]>q[1]]
        return sg(s)
    return f
feats();ALL=[x for v in V.values() for x in v];IDS=sorted({x['id'] for x in ALL});random.Random(1).shuffle(IDS);FO={i:k%5 for k,i in enumerate(IDS)}
VI=defaultdict(list)
for (i,t),v in V.items():VI[i].append(v)
def du(p,ids=IDS,lo=90):
    P=[v for i in ids for v in VI[i]];b=sorted((z for v in P if (z:=max((p[x['id'],x['t'],x['c']] for x in v if x['det']),default=None)) is not None),reverse=True);C=sorted(-p[x['id'],x['t'],x['c']] for v in P for x in v)
    return sum(bisect.bisect_right(C,-b[math.ceil(r/100*len(b))-1]) for r in range(lo,100))/(100-lo)/len(P)
key=lambda x:(x['id'],x['t'],x['c'])
def job(a):   # (đặc trưng, mô hình, chia, đích, tỉ lệ huấn luyện, seed)
    f,mo,chia,di,fr,sd=a;fit=newton if mo=='logit' else gbdt;o={};y=lambda x:x[di]
    fo={'cv':lambda x:FO[x['id']],'trong mẫu':lambda x:0,'nửa':lambda x:int(x['h']=='0_140')}[chia];r=random.Random(sd)
    for q in sorted({fo(x) for x in ALL}):
        te=[x for x in ALL if fo(x)==q];tr=te if chia=='trong mẫu' else [x for x in ALL if fo(x)!=q]
        if fr<1: I=sorted({x['id'] for x in tr});I=set(r.sample(I,max(8,int(fr*len(I)))));tr=[x for x in tr if x['id'] in I]
        m=fit([x['F'][f] for x in tr],[y(x) for x in tr])
        for x in te:o[key(x)]=m(x['F'][f])
    return o
def auc_r(p):
    from itertools import groupby
    R=[(max(p[key(x)] for x in v),any(x['det'] for x in v)) for (i,t),v in V.items() if t];P=[a for a,b in R if b];N=[a for a,b in R if not b];return sum((a>b)+.5*(a==b) for a in P for b in N)/len(P)/len(N)
if __name__=='__main__':
    J={}
    for f in('M0','G','SO','VB','HET'):
        for mo in('logit','gbdt'):
            for ch in('trong mẫu','cv','nửa'):J[f,mo,ch]=(f,mo,ch,'det',1,0)
    for fr in(.15,.3,.6):
        for sd in range(4):
            for f in('M0','G','HET'):J[f,'logit',f'cv {fr} s{sd}']=(f,'logit','cv','det',fr,sd)
    for f in('G','HET'):
        for mo in('logit','gbdt'):J['miss',f,mo]=(f,mo,'cv','miss',1,0)
    with Pool(9) as p:R=dict(zip(J,p.map(job,J.values(),chunksize=1)))
    r=random.Random(0);BS=[r.choices(IDS,k=len(IDS)) for _ in range(150)]
    def so(p,b,ci=1):
        a=100*(du(p)/du(b)-1)
        if not ci:return f'{a:+.1f}%'
        z=sorted(100*(du(p,s)/du(b,s)-1) for s in BS);return f'{a:+.1f}% [{z[3]:+.1f};{z[-4]:+.1f}]'
    b=R['M0','logit','cv'];print('nền chỉ-điểm logit cv: %.3f chunk/vòng, AUC vòng≥2 %.3f'%(du(b),auc_r(b)))
    print('\n(1) H1/H2/H3/H4: trong mẫu so với ngoài mẫu')
    for k in list(R):
        if len(k)==3 and k[0] in('M0','G','SO','VB','HET') and k[2] in('trong mẫu','cv','nửa'):print(f'  {k[0]:4s}{k[1]:6s}{k[2]:10s} {so(R[k],b,k[2]!="nửa")}  AUC {auc_r(R[k]):.3f}')
    print('\n(2) H1 đường học (TB 4 lần rút câu huấn luyện, so M0 cùng cỡ)')
    for fr in(.15,.3,.6):print(f'  {int(fr*205)} câu:',{f:round(sum(100*(du(R[f,"logit",f"cv {fr} s{s}"])/du(R["M0","logit",f"cv {fr} s{s}"])-1) for s in range(4))/4,1) for f in('G','HET')})
    print('\n(3) H5 đích khác: P(còn thiếu) × điểm M0')
    for f in('G','HET'):
        for mo in('logit','gbdt'):p={k:b[k]*v for k,v in R['miss',f,mo].items()};print(f'  {f} {mo}',so(p,b),'AUC %.3f'%auc_r(p))
    orc={key(x):b[key(x)]*(1 if x['miss'] else 1e-6) for x in ALL};print('  oracle miss',so(orc,b))
    json.dump({'|'.join(k):{'~'.join(map(str,a)):v for a,v in R[k].items()} for k in R if k in(('M0','logit','cv'),('HET','gbdt','cv'),('HET','logit','cv'),('G','logit','cv'))},open('est_pred.json','w'))
