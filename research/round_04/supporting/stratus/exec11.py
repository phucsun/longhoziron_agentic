"""EXEC-11. python3 exec11.py kiem | A | B   (không gọi model)"""
import sys,json,re,ast,random,subprocess,tempfile,itertools,inspect,collections
import exec8 as X,exec9 as X9,exec10 as X10
class T(ast.NodeTransformer):
    n=0
    def g(s,k,a,b,op):s.n+=1;return ast.Call(ast.Name('__g',ast.Load()),[ast.Constant(f'{k}{s.n}'),a,b,ast.Constant(op)],[])
    def visit_Compare(s,x):
        s.generic_visit(x);O={ast.Lt:'<',ast.LtE:'<=',ast.Gt:'>',ast.GtE:'>='}
        return s.g('so',x.left,x.comparators[0],O[type(x.ops[0])]) if len(x.ops)==1 and type(x.ops[0]) in O else x
    def visit_Call(s,x):
        s.generic_visit(x)
        return s.g('mm',x.args[0],x.args[1],x.func.id) if isinstance(x.func,ast.Name) and x.func.id in('min','max') and len(x.args)==2 and not x.keywords else x
def inst(code):t=ast.parse(code);t=T().visit(t);ast.fix_missing_locations(t);return ast.unparse(t)
RUN='''import json,sys,copy
D=json.load(sys.stdin);LOG=None
def __g(k,a,b,op):
    if LOG is not None and isinstance(a,(int,float)) and isinstance(b,(int,float)):LOG.append([k,a-b,op])
    return {'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b,'min':min(a,b),'max':max(a,b)}[op] if op in('min','max') or True else None
def put(s,W):
    for t,i,f,v in W:s.setdefault(t,{}).setdefault(i,{})[f]=v
out=[]
for d in D:
    g={'__g':__g};exec(d["code"],g);s=copy.deepcopy(d["s0"]);LOG=[];sk=set(d["skip"]);bad=0;err=None
    try:
        for e in d["E"]:
            if e["id"] in sk:continue
            w=e["writer"]
            if w in("user","agent"):i=e["input"];W=[[i["table"],i["id"],i["field"],i["value"]]]
            else:W=[list(q) for q in g[w](copy.deepcopy(s),dict(id=e["id"],writer=w,input=copy.deepcopy(e["input"])))]
            if d["check"]:
                bad+=sorted(map(json.dumps,W))!=sorted(map(json.dumps,e["writes"]));W=e["writes"]
            put(s,W)
    except Exception as ex:err=repr(ex)[:80];s=None
    out.append(dict(s=s,bad=bad,err=err,log=LOG if d["log"] else None))
print(json.dumps(out))'''
def runs(jobs):
    for j in jobs:X.safe  # mã đã qua bộ lọc của exec8 khi sinh
    r=subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',RUN],input=json.dumps(jobs),capture_output=True,text=True,cwd=tempfile.gettempdir(),timeout=120);assert not r.returncode,r.stderr[-300:];return json.loads(r.stdout)
high=lambda d,op:(d>0 or d==0 and op in('>=',)) if op in('>','>=') else (d>0 or d==0 and op=='<') # phía cao: '<' sai khi d>=0
def zone(F):
    Z=collections.defaultdict(lambda:[None,None])   # [max phía thấp, min phía cao]
    for k,d,op in F:
        z=Z[k]
        if high(d,op):z[1]=d if z[1] is None else min(z[1],d)
        else:z[0]=d if z[0] is None else max(z[0],d)
    return Z
def flags(F,C):
    Z=zone(F);o=[]
    for k,d,op in C:
        a,b=Z[k] if k in Z else(None,None)
        if not(a is not None and d<=a or b is not None and d>=b):o.append((k,d,a,b))
    return o
code=lambda z:re.findall(r'```python\n(.*?)```',z['turns'][-1],re.S)[-1]
def cert(w,c):
    ag=[e['id'] for e in w['E'] if e['writer']=='agent'];i=inst(c);f,g=runs([dict(code=i,s0=w['s0'],E=w['E'],skip=[],check=1,log=1),dict(code=i,s0=w['s0'],E=w['E'],skip=ag,check=0,log=1)])
    return f['bad'],flags(f['log'],g['log']),(X.score(w,g['s'])['exact'] if g['s'] else 0)
def A():
    Z=[z for z in map(json.loads,open(X10.F)) if z['arm']=='PROG' and z['khop']];S=collections.defaultdict(set);R=[]
    for z in Z:S[z['seed']].add(json.dumps(z['state']))
    for z in sorted(Z,key=lambda z:(z['seed'],z['k'])):
        b,fl,ok=cert(X10.clean(X10.world(z['seed'])),code(z));assert b==0 and ok==z['exact'];R.append((z['exact'],bool(fl),len(S[z['seed']])>1));print(z['seed'],z['k'],'đúng' if ok else 'SAI','| cờ',sorted(set(fl))[:4],'| bất đồng',len(S[z['seed']])>1)
    for nm,i in(('biên điều kiện',1),('bất đồng mẫu',2)):print(nm,'| mẫu sai bị cờ',sum(r[i] for r in R if not r[0]),'/',sum(not r[0] for r in R),'| mẫu đúng bị cờ',sum(r[i] for r in R if r[0]),'/',sum(r[0] for r in R))
def B():
    Z=[z|dict(n=60) for z in map(json.loads,open(X.F)) if z['arm'] in('PROG','CODE') and z['khop']]+[z for z in map(json.loads,open(X9.F)) if z['arm'] in('PROG','PROG_H') and z.get('khop')];new=[X.world(s) for s in range(5000,5020)];q=[0]*6
    for z in Z:
        w=X.world(z['seed']) if z['n']==60 else X9.world(z['seed'],z['n']);ag=[e['id'] for e in w['E'] if e['writer']=='agent'];r=random.Random(z['seed']);ex=r.sample([e['id'] for e in w['E'] if e['writer'] in('user','shop')],10);c=code(z)
        V=[(w,list(v)) for k in(1,2) for v in itertools.combinations(ag,k)]+[(w,[e]) for e in ex]+[(v,[e['id'] for e in v['E'] if e['writer']=='agent']) for v in new]
        for i,((v,sk),o) in enumerate(zip(V,runs([dict(code=c,s0=v['s0'],E=v['E'],skip=sk,check=0,log=0) for v,sk in V]))):
            t=X.replay(v['s0'],[e for e in v['E'] if e['id'] not in sk],X.TRUE)[0];k=0 if i<6 else 2 if i<16 else 4;q[k]+=o['s']==json.loads(json.dumps(t));q[k+1]+=1
    print('chương trình',len(Z),'| B1 tập con lệnh agent',f'{q[0]}/{q[1]}','| B1 bỏ sự kiện ngoài',f'{q[2]}/{q[3]}','| B2 vết mới',f'{q[4]}/{q[5]}')
def kiem():
    w=X.world(700);src=''.join(inspect.getsource(f) for f in(X.shop,X.repricer,X.reorder));print('chương trình thật: lệch, cờ, đúng',cert(w,src)[0],len(cert(w,src)[1]),cert(w,src)[2])
    # kiểm mệnh đề: dịch ngưỡng ngẫu nhiên; bản nào còn khớp lịch sử mà bản gốc không bị cờ thì phản thực phải giống hệt
    r=random.Random(0);n=k=0;co=[0,0]
    for s in range(1000,1060):
        w=X.world(s);b,fl,_=cert(w,src);ag=[e['id'] for e in w['E'] if e['writer']=='agent'];V=[src.replace('>=5',f'>={r.randint(2,9)}').replace('>60',f'>{r.randint(45,75)}') for _ in range(8)]
        O=runs([dict(code=v,s0=w['s0'],E=w['E'],skip=sk,check=c,log=0) for v in V for sk,c in(([],1),(ag,0))]);g=runs([dict(code=src,s0=w['s0'],E=w['E'],skip=ag,check=0,log=0)])[0]['s']
        for f,c in zip(O[::2],O[1::2]):
            if f['bad']==0:
                if not fl:n+=1;k+=c['s']!=g
                else:co[0]+=1;co[1]+=c['s']!=g
    print('mệnh đề: bản dịch ngưỡng khớp lịch sử, không cờ:',n,'| khác phản thực:',k,'(phải là 0) | có cờ:',co[0],'khác:',co[1])
if __name__=='__main__':globals()[sys.argv[1]]()
