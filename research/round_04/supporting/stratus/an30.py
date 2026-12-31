"""Kiểm theo Codex 92 (thăm dò). (1) ký hiệu TOP trong dữ liệu; (2) trạng thái cuối của các nhóm đã sửa có bằng R(t) thật cho MỘT t chung không; (3) nhân chứng cả nhóm của ca vi phạm; (4) chỉ dùng 120 mẫu ngẫu nhiên cuối, và đảo thứ tự mẫu.
python3 an30.py TT24 TT25 N"""
import sys,glob,random,types,collections,copy,an25 as A
from concurrent.futures import ProcessPoolExecutor
K=types.ModuleType('k');exec(open('an26.py').read().replace("return dict(seed=d['seed'],v=d['v'],m=r)","return dict(seed=d['seed'],v=d['v'],m=r,out=out,Y=Y,cur=cur,rt=rt,G=dict(G),fd=fd)").replace("if __name__=='__main__':","if 0:"),K.__dict__)
N='∅';P='TRỘI, nhóm đọc-ghi (đề xuất)';E_='đọc-ghi, sớm nhất';M2='một nghiệm, nhóm đọc-ghi';DA='đa số, nhóm đọc-ghi';MS=('τ sớm nhất (f5c)','đồng ghi, hai thời điểm',E_,P)
def one(a):
    p,f=a;D=A.load(f);ks={(d['seed'],d['v']) for d in D};z={(d['seed'],d['v']):d for g in glob.glob(p+'*.pkl') for d in A.load(g) if (d['seed'],d['v']) in ks};C=collections.Counter();L=[];m_=collections.defaultdict(list)
    for d in D:
        zz=z[d['seed'],d['v']]
        for y in d['r']['Y']:
            for x in y:
                if isinstance(x[3],str) and ('u22a4' in x[3] or '\u22a4' in x[3]):C['TOP dài',len(x[3])]+=1
        q=K.case(zz,d,random.Random(0));o,cur,rt=q['out'],q['cur'],q['rt']
        for m in MS:
            x,tt=o[m];KS=[k for g,kk in q['G'].items() if g in tt for k in kk];ok=any(all(x.get(k,N)==R.get(k,N) for k in KS) for R in zz['TR']);C[m,'có sửa']+=bool(KS);C[m,'không bằng R(t) nào với một t chung']+=bool(KS) and not ok
        if q['m'][P]['inv']:
            x=o[P][0];G2=collections.defaultdict(list)
            for g,kk in q['G'].items():G2[q['fd'](g)]+=kk
            for g,kk in G2.items():
                c=[cur.get(k,N) for k in kk];v=[x.get(k,N) for k in kk]
                if v==c:continue
                # chỉ thay nhóm này trong trạng thái THẬT R(0): vi phạm do chính nhóm hay do ghép?
                s={**rt,**dict(zip(kk,v))};b=K.Q.inv(K.st({k:w for k,w in s.items() if w!=N}),d['s0'],d['E'])>0
                if b:
                    W=[y for y in q['Y'] if [y.get(k,N) for k in kk]==v];L.append((d['seed'],d['v'],'nhóm',g[:2],'số ô',len(kk),'nhân chứng khớp cả nhóm',len(W),'trong đó tự vi phạm',sum(K.Q.inv(K.st({k:w for k,w in y.items() if w not in(N,'\u22a4','\\u22a4')}),d['s0'],d['E'])>0 for y in W),'/',len(q['Y'])))
        m_['gốc'].append(dict(seed=d['seed'],v=d['v'],m=q['m']))
        for nm,f_ in(('120 mẫu cuối',lambda Y:Y[-120:]),('đảo thứ tự',lambda Y:random.Random(d['seed']*100+d['v']).sample(Y,len(Y)))):
            e=dict(d,r=dict(d['r'],Y=f_(d['r']['Y'])));m_[nm].append({k:w for k,w in K.case(zz,e,random.Random(0)).items() if k in('seed','v','m')})
    return C,L,dict(m_)
if __name__=='__main__':
    C=collections.Counter();L=[];R=collections.defaultdict(list)
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for c,l,m in ex.map(one,[(sys.argv[1],f) for f in sorted(glob.glob(sys.argv[2]+'*.pkl'))]):
            C+=c;L+=l
            for k in m:R[k]+=m[k]
    for k in sorted(C,key=str):print(k,C[k])
    for l in sorted(L):print(*l)
    S=sorted({r['seed'] for r in R['gốc']});rg=random.Random(0);BS=[rg.choices(S,k=len(S)) for _ in range(1000)]
    for nm in R:
        g=collections.defaultdict(list)
        for r in R[nm]:g[r['seed']].append(r)
        sm=lambda ss,m,k:sum(r['m'][m][k] for s in ss for r in g[s]);go=lambda ss,m:100*(1-sm(ss,m,'con')/sm(ss,m,'can'));ph=lambda ss,m:100*sm(ss,m,'pha')/sm(ss,m,'can')
        ci=lambda f:(lambda v:f'{f(S):.1f} [{v[25]:.1f};{v[974]:.1f}]')(sorted(map(f,BS)))
        print(nm,'|',' | '.join(f"{m}: gỡ {go(S,m):.1f}, phá {ph(S,m):.2f}, vi phạm {sm(S,m,'inv')}" for m in(P,DA,M2)),'| H1',ci(lambda b:go(b,P)-go(b,E_)),'| H3 phá',ci(lambda b:ph(b,P)-ph(b,M2)),'| H4 gỡ',ci(lambda b:go(b,P)-go(b,DA)))
