"""VI: vì sao luật đa số ngang/hơn luật trội ở EXEC-26; H2 với 120 mẫu. python3 arch/dabo.py TT24 TT25 N"""
import sys,os,glob,random,types,collections
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import an25 as A
from concurrent.futures import ProcessPoolExecutor
K=types.ModuleType('k');exec(open(os.path.join(sys.path[0],'an26.py')).read().replace("return dict(seed=d['seed'],v=d['v'],m=r)","return dict(seed=d['seed'],v=d['v'],m=r,out=out,Y=Y,cur=cur,rt=rt,G=dict(G),fd=fd)").replace("if __name__=='__main__':","if 0:"),K.__dict__)
N='∅';P='TRỘI, nhóm đọc-ghi (đề xuất)';DA='đa số, nhóm đọc-ghi';E_='đọc-ghi, sớm nhất'
def one(a):
    p,f=a;D=A.load(f);ks={(d['seed'],d['v']) for d in D};z={(d['seed'],d['v']):d for g in glob.glob(p+'*.pkl') for d in A.load(g) if (d['seed'],d['v']) in ks};L=[];R=[]
    for d in D:
        zz=z[d['seed'],d['v']];q=K.case(zz,d,random.Random(0));cur,rt,Y=q['cur'],q['rt'],q['Y'];G=collections.defaultdict(list)
        for g,kk in q['G'].items():G[q['fd'](g)]+=kk
        mot=zz['r']['mot'][0];ms={**cur,**{tuple(x[:3]):x[3] for x in mot[0]}} if mot else None
        for g,kk in G.items():
            Z=[tuple(y.get(k,N) for k in kk) for y in Y]
            if any(K.TOP in x for x in Z) or len(set(Z))==1:continue
            t=tuple(rt.get(k,N) for k in kk);c=collections.Counter(Z);w=Z[:-120];r=Z[-120:];mj=lambda X:max(dict.fromkeys(X),key=collections.Counter(X).get) if X else None
            sel=lambda m:tuple(q['out'][m][0].get(k,N) for k in kk);nom=tuple(ms.get(k,N) for k in kk) if ms else None
            L.append(dict(khac=len(c),mau=len(Z),co=t in c,tile=c[t]/len(Z),ds=mj(Z)==t,troi=sel(P)==t,giongnhau=sel(P)==sel(DA),deu=int(t in c)/len(c),nom=nom==t,ds_nom=mj(Z)==nom,ds_nc=mj(w)==t if w else None,ds_nn=mj(r)==t,somnhat=sel(E_)==t,hds=K.H(mj(Z),t),htroi=K.H(sel(P),t),bichan=any(K.H(mj(Z),u)>K.H(tuple(cur.get(k,N) for k in kk),u) for u in set(Z)),top=c.most_common(1)[0][1]/len(Z)))
        for nm,YY in(('gốc',d['r']['Y']),('120',d['r']['Y'][-120:])):R.append((nm,dict(seed=d['seed'],m=K.case(zz,dict(d,r=dict(d['r'],Y=YY)),random.Random(0))['m'])))
    return L,R
if __name__=='__main__':
    L=[];R=[]
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for l,r in ex.map(one,[(sys.argv[1],f) for f in sorted(glob.glob(sys.argv[2]+'*.pkl'))]):L+=l;R+=r
    m=lambda k:sum(x[k] for x in L if x[k] is not None)/max(1,sum(x[k] is not None for x in L));print('nhóm chưa nhất trí, không có ⊤:',len(L))
    print('số kết quả khác nhau TB',round(m('khac'),1),'trên số mẫu TB',round(m('mau'),1),'| tỉ trọng phiếu của kết quả đông nhất',round(m('top'),2))
    print('kết quả đúng có trong mẫu',round(100*m('co'),1),'% | đúng cả nhóm: đa số',round(100*m('ds'),1),'trội',round(100*m('troi'),1),'chương trình LLM gốc',round(100*m('nom'),1),'bốc đều trên kết quả KHÁC NHAU',round(100*m('deu'),1),'sớm nhất',round(100*m('somnhat'),1))
    print('đa số trùng chương trình LLM gốc',round(100*m('ds_nom'),1),'% | trội = đa số',round(100*m('giongnhau'),1),'%');print('đa số chỉ trên nhân chứng',round(100*m('ds_nc'),1),'chỉ trên 120 ngẫu nhiên',round(100*m('ds_nn'),1),'| ô sai/nhóm: đa số',round(m('hds'),2),'trội',round(m('htroi'),2))
    for a,b in((1,0),(0,1)):
        Q=[x for x in L if x['ds']==bool(a) and x['troi']==bool(b)];print('đa số',bool(a),'trội',bool(b),':',len(Q),'| đáp án đa số bị ràng buộc loại:',sum(x['bichan'] for x in Q))
    for nm in('gốc','120'):
        g=collections.defaultdict(list)
        for k,r in R:
            if k==nm:g[r['seed']].append(r)
        S=sorted(g);rg=random.Random(0);BS=[rg.choices(S,k=len(S)) for _ in range(1000)];sm=lambda ss,m,k:sum(r['m'][m][k] for s in ss for r in g[s]);f=lambda ss:100*(sm(ss,P,'pha')-sm(ss,E_,'pha'))/sm(ss,P,'can');v=sorted(map(f,BS));h5=lambda ss:100*(sm(ss,'τ sớm nhất (f5c)','con')-sm(ss,'τ tiên tri (f5c)','con'))/sm(ss,P,'can');u=sorted(map(h5,BS))
        print('H2',nm,f'{f(S):.3f} [{v[25]:.3f};{v[974]:.3f}] (đạt nếu cận trên <=1) | H5 {h5(S):.3f} [{u[25]:.3f};{u[974]:.3f}] | H6 vi phạm',sm(S,P,'inv'),'xung đột f5c',sm(S,'τ sớm nhất (f5c)','xd'),'đọc-ghi',sm(S,P,'xd'))
