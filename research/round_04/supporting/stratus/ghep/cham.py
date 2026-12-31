"""Chấm: GHÉP so với K chương trình trọn vẹn. Luật thật chỉ để chấm. python3 ghep/cham.py TV CT V0 N RA"""
import sys,os,json,collections,random,subprocess,tempfile
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import goi as G,exec21 as Q
from goi import X,E,M
from concurrent.futures import ProcessPoolExecutor
N='∅';J=lambda z:json.loads(json.dumps(z));fl=lambda s:{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()};H=lambda a,b:sum(a.get(k,N)!=b.get(k,N) for k in set(a)|set(b))
HERE=os.path.dirname(os.path.abspath(__file__))
RUN='import json,sys,copy\nSRC='+repr(X.RUN.replace('d=json.load(sys.stdin);g={}','').replace('print(json.dumps(dict(bad=bad,r=r)))','OUT=dict(bad=len(bad),r=r)'))+'\nR=[]\nfor d in json.load(sys.stdin):\n    g={"d":d,"g":{},"json":json,"copy":copy}\n    try:exec(SRC,g);R.append(g["OUT"])\n    except Exception as e:R.append(dict(bad=-1,r=None))\nprint(json.dumps(R))'
def cts(jobs):
    r=subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',RUN],input=json.dumps(jobs),capture_output=True,text=True,cwd=tempfile.gettempdir(),timeout=170);assert not r.returncode,r.stderr[-400:];return json.loads(r.stdout)
def luat(R,cur):
    """R: [(trạng thái phẳng, khối lượng)]"""
    K=set(cur).union(*[set(z) for z,_ in R]);P={k:collections.Counter() for k in K}
    for z,p in R:
        for k in K:P[k][z.get(k,N)]+=p
    cl=lambda d:{k:v for k,v in d.items() if v!=N}
    return dict(MBR=max((z for z,_ in R),key=lambda z:sum(P[k][z.get(k,N)] for k in K)),MAP=max(R,key=lambda q:q[1])[0],bien=cl({k:P[k].most_common(1)[0][0] for k in K}),nhat_tri=cl({k:next(iter(P[k])) if len(P[k])==1 else cur.get(k,N) for k in K}),tin=sum(max(p.values()) for p in P.values())/len(P))
def one(a):
    s,tv,ct,V0=a;P=M.rules(s)[0];h=J(E.nw(P,s));vs=[J(E.nw(P,V0+j)) for j in range(20)];sk=lambda v:[e['id'] for e in v['E'] if e['writer']=='agent'];out=[]
    gh=[]
    if tv:
        for i in range(0,20,5):z=G.box([dict(code=tv['code'],hist=[h['s0'],h['E']],vet=[[v['s0'],v['E'],sk(v)] for v in vs[i:i+5]])],ham='nhieu')[0];gh+=z['ra'];print('  giây',s,i,z['giay'],file=sys.stderr,flush=True)
    else:gh=[{}]*20
    pr=[cts([dict(code=G.X9 and M.Y.code(c),s0=v['s0'],E=v['E']) for v in vs]) for c in ct]
    for j,v in enumerate(vs):
        cur,rt=fl(v['st']),fl(v['rt']);r=dict(seed=s,v=j,can=H(cur,rt),m={})
        def cham(n,o,**kw):
            o=fl(o) if o and not isinstance(next(iter(o)),tuple) else o;K=set(cur)|set(rt)|set(o);g=lambda d,k:d.get(k,N);S=collections.defaultdict(dict)
            for (t,i,f),x in o.items():S.setdefault(t,{}).setdefault(i,{})[f]=x
            for t in('ord','po','item','cat'):S.setdefault(t,{})
            r['m'][n]=dict(con=H(o,rt),pha=sum(g(cur,k)==g(rt,k)!=g(o,k) for k in K),sai=sum(g(o,k)!=g(cur,k) and g(o,k)!=g(rt,k) for k in K),sua=sum(g(o,k)!=g(cur,k) for k in K),inv=int(Q.inv(S,v['s0'],v['E'])>0))
        cham('không sửa',cur)
        if tv:
            z=gh[j];r['info']={w:{k:x for k,x in q.items() if k!='xd'} for w,q in z['info'].items()};r['n']=len(z['R']) if 'R' in z else 0
            L=luat([(fl(x),p) for x,p in z['R']],cur) if 'R' in z else dict(MBR=cur,MAP=cur,bien=cur,nhat_tri=cur,tin=0);r['tin']=L.pop('tin')
            for n,o in L.items():cham('GHÉP '+n,o)
            r['co']=int('R' in z and any(H(fl(x),rt)==0 for x,_ in z['R']))
        ps=[p[j] for p in pr];r['bad']=[p['bad'] for p in ps]
        for K in(1,3):
            if len(ps)<K:continue
            q=[p for p in ps[:K] if p['r'] is not None];ok=[p for p in q if p['bad']==0]
            def vote(L):c=collections.Counter(json.dumps(p['r'],sort_keys=True) for p in L);return json.loads(c.most_common(1)[0][0]) if L else None
            for n,L in((f'{K} chương trình, đa số',ok or q),(f'{K} chương trình, chỉ dùng khi khớp vết',ok)):cham(n,fl(vote(L)) if L else cur)
        out.append(r)
    return out
def bang(R,ms=None):
    S=sorted({r['seed'] for r in R});g=collections.defaultdict(list)
    for r in R:g[r['seed']].append(r)
    q=random.Random(0);BS=[q.choices(S,k=len(S)) for _ in range(1000)];sm=lambda ss,m,k:sum(r['m'][m][k] for s in ss for r in g[s]);cn=lambda ss:sum(r['can'] for s in ss for r in g[s]);go=lambda ss,m:100*(1-sm(ss,m,'con')/cn(ss));ph=lambda ss,m:100*sm(ss,m,'pha')/cn(ss)
    ci=lambda f:(lambda v:f'{f(S):.1f} [{v[25]:.1f};{v[974]:.1f}]')(sorted(map(f,BS)));print(len(R),'ca',len(S),'cơ chế, ô hư hại',cn(S));ms=ms or list(R[0]['m'])
    for m in ms:print(f"{m:44s} gỡ {ci(lambda b:go(b,m))} | phá {ci(lambda b:ph(b,m))} | ô sửa sai {sm(S,m,'sai')}/{sm(S,m,'sua')} | vi phạm BB {sm(S,m,'inv')} | đúng trọn {sum(r['m'][m]['con']==0 for r in R)}")
    return S,g,ci,go,ph
if __name__=='__main__':
    rd=lambda f:[json.loads(l) for l in open(HERE+'/'+f)] if os.path.exists(HERE+'/'+f) else []
    tv={z['seed']:z for z in rd(sys.argv[1]) if z['k']==0};ct=collections.defaultdict(list)
    for z in sorted(rd(sys.argv[2]),key=lambda z:z['k']):ct[z['seed']].append(z)
    J_=[(s,tv.get(s),ct[s],int(sys.argv[3])) for s in sorted(set(tv)|set(ct))]
    with ProcessPoolExecutor(int(sys.argv[4])) as ex:R=sum(ex.map(one,J_),[])
    open(HERE+'/'+sys.argv[5],'w').write('\n'.join(map(json.dumps,R)));K3=min(len(r['bad']) for r in R)
    bang(R,[m for m in R[0]['m'] if not(m[0]=='3' and K3<3)])
    if tv:
        E_=[(r['seed'],w,'tràn' if 'tran' in q else 'lỗi' if 'loi' in q else 'không ai ghi được' if q.get('thua') else 'rỗng') for r in R for w,q in r['info'].items() if not q.get('hop')];print('ca có tập rỗng trên vết hiện tại:',len({(r['seed'],r['v']) for r in R if any(not q.get('hop') for q in r['info'].values())}),collections.Counter(E_));print('ca có kết quả',sum(r['n']>0 for r in R),'| sự thật nằm trong tập',sum(r['co'] for r in R),'| một trạng thái',sum(r['n']==1 for r in R),'| một trạng thái mà sai',[(r['seed'],r['v'],r['m']['GHÉP MBR']['con']) for r in R if r['n']==1 and r['m']['GHÉP MBR']['con']])
