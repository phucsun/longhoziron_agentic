"""EXEC-13 (không gọi model). python3 exec13.py unit | dev P T | conf P T"""
import sys,json,subprocess,tempfile,collections
import exec8 as X,exec9 as X9,exec10 as X10,exec11 as Y,exec12 as X12
SRC=open(X.H+'/setexec.py').read()
def srun(jobs):
    r=subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',SRC],input=json.dumps(jobs),capture_output=True,text=True,cwd=tempfile.gettempdir(),timeout=1500);assert not r.returncode,r.stderr[-500:];return json.loads(r.stdout)
import hashlib
X12h=lambda t:t and hashlib.sha256(t.encode()).hexdigest()[:16]
J=lambda x:json.loads(json.dumps(x))
def rng(E,s0,skip=()):   # đối chứng: miền giá trị thô của input và trường số (không xem chương trình)
    R=collections.defaultdict(list);s=X.copy.deepcopy(s0)
    for e in E:
        if e['id'] in skip:continue
        yield_=[]
        if e['writer']=='shop':
            i=e['input'];it=s['item'][i['item']];R['qty'].append(i['qty']);R['stock_shop'].append(it['stock']);R['gross'].append(it['price']*i['qty'])
        elif e['writer'] in('repricer','reorder'):
            for x in s['item'].values():
                for f in('stock','cost'):R[e['writer']+f].append(x[f])
                for f in s['cat'][x['cat']]:R[e['writer']+f].append(s['cat'][x['cat']][f])
        yield e,R,s
def ranges(E,s0,step,skip=()):
    R=None
    for e,R,s in rng(E,s0,skip):X.put(s,step(s,e))
    return R
fac=lambda s,e:e['writes']
def one(c0,hist,v,P):
    """trả kết quả mọi cách trên một truy vấn"""
    c=Y.inst(c0);sk=[e['id'] for e in v['E'] if e['writer']=='agent'];O=Y.runs([dict(code=c,s0=w['s0'],E=w['E'],skip=[],check=1,log=1) for w in hist]+[dict(code=c,s0=v['s0'],E=v['E'],skip=[],check=1,log=1),dict(code=c,s0=v['s0'],E=v['E'],skip=sk,check=0,log=1)])
    own,q=O[-2],O[-1];H=sum((o['log'] for o in O[:-2]),[]);ok=q['s']==J(v['rt']);base=dict(h=X12h(json.dumps(q['s'],sort_keys=True)),ok=ok,own_ok=own['bad']==0 and not own['err'],gap=len(Y.flags(H,q['log'])),gap_own=len(Y.flags(H+own['log'],q['log'])))
    rt=ranges(v['E'],v['s0'],lambda s,e:P[e['writer']](s,e),sk);
    def out(Rs):
        A={k:(min(min(R[k]) for R in Rs if R[k]),max(max(R[k]) for R in Rs if R[k])) for k in set().union(*Rs) if any(R[k] for R in Rs)}
        return sum(k not in A or not A[k][0]<=x<=A[k][1] for k in rt for x in rt[k])
    Hs=[ranges(w['E'],w['s0'],fac) for w in hist];base|=dict(rng=out(Hs),rng_own=out(Hs+[ranges(v['E'],v['s0'],fac)]))
    Z=collections.defaultdict(set)
    for k,d,op in H:Z[k].add(Y.high(d,op))
    base['cov']=int(all(len(Z[k])==2 for k in {x[0] for x in H}|{x[0] for x in q['log']}));z=Y.zone(H);base['glob']=int(all(a is not None and b is not None and b-a<=1 for a,b in(z[k] for k in {x[0] for x in H}|{x[0] for x in q['log']})))
    for nm,o in(('set',0),('set_own',1)):
        r=srun([dict(code=c,hist=[[w['s0'],w['E']] for w in hist],s0=v['s0'],E=v['E'],skip=sk,own=o)])[0];T={(t,i,f):x for t in J(v['rt']) for i in J(v['rt'])[t] for f,x in J(v['rt'])[t][i].items()}
        d=dict(h=X12h(r.get('h')),n=r['n'],bad=r['bad'],badq=r['badq'])
        if r['n'] and r['n']>0:
            C={tuple(k):x for k,x in r['S']};cur={(t,i,f):x for t in J(v['st']) for i in J(v['st'])[t] for f,x in J(v['st'])[t][i].items()}
            d|=dict(ok=int(r['n']==1 and C==T),K=r['K'],cert=len(C),wrong=sum(T.get(k,'∅')!=x for k,x in C.items())+sum(k not in C and [*k] not in r['amb'] for k in T),nhiem=sum(cur.get(k,'∅')!=T.get(k,'∅') for k in set(cur)|set(T)),amb=len(r['amb']),need_id=sum(len({x==cur.get(tuple(k),'∅') for x in vs})==1 for k,vs in zip(r['amb'],r['ambval'])),chua=int(all(T.get(tuple(k),'∅') in vs for k,vs in zip(r['amb'],r['ambval'])) if len(r['ambval'][0] if r['ambval'] else [])<40 else 1))
        base[nm]=d
    return base
def dev(p,T):
    Z=[z|dict(n=60) for z in map(json.loads,open(X.F)) if z['arm'] in('PROG','CODE') and z['khop']]+[z for z in map(json.loads,open(X9.F)) if z['arm'] in('PROG','PROG_H') and z.get('khop')];new=[X.world(s) for s in range(5000,5020)]
    for i,z in enumerate(Z):
        if i%int(T)==int(p):
            w=X.world(z['seed']) if z['n']==60 else X9.world(z['seed'],z['n'])
            for j,v in enumerate(new):print(json.dumps(dict(prog=i,n=z['n'],seed=z['seed'],arm=z['arm'],v=j)|one(Y.code(z),[w],v,X.TRUE)),flush=True)
def nw(P,s):
    g=dict(vars(X));g['TRUE']=P;exec(X12.inspect.getsource(X.world),g);return g['world'](s)
def conf(p,T):
    Z=[z for z in map(json.loads,open(X10.F)) if z['arm']=='PROG' and z['khop']]
    for i,z in enumerate(Z):
        if i%int(T)==int(p):
            w=X10.clean(X10.world(z['seed']));P=X10.rules(z['seed'])[0]
            for j in range(20):print(json.dumps(dict(prog=i,n=60,seed=z['seed'],arm=z['arm'],k=z['k'],v=j)|one(Y.code(z),[w],nw(P,7000+j),P)),flush=True)
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
