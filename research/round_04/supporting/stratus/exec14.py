"""EXEC-14 F2 (cấu trúc là ẩn số). python3 exec14.py run P T HAT_VET0 | an TEP"""
import sys,json,collections,exec13 as E,exec13b as B,exec8 as X,exec10 as X10,exec11 as Y
SRC='SETEXEC='+repr(open(X.H+'/setexec2.py').read().split("if __name__=='__main__'")[0])+'\n'+open(X.H+'/f2exec.py').read()
def box(J):
    r=E.subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',SRC],input=json.dumps(J),capture_output=True,text=True)
    if r.returncode:print(r.stderr[-900:],file=sys.stderr)
    return [json.loads(l) for l in r.stdout.splitlines()]
def jobs(Z,V0,nv=20):
    for i,z in enumerate(Z):
        h=X10.clean(X10.world(z['seed']));P=X10.rules(z['seed'])[0];c=Y.inst(Y.code(z))
        for j in range(nv):
            v=E.nw(P,V0+j);yield i,z,j,dict(code=c,ops=B.ops(c),hist=[[h['s0'],h['E']]],s0=v['s0'],E=v['E'],rt=v['rt'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'],cap=400,width=60)
def run(p,T,V0,F=X10.F):
    Z=[z for z in map(json.loads,open(F)) if z['arm']=='PROG' and z['khop']];L=[q for q in jobs(Z,int(V0))][int(p)::int(T)]
    for (i,z,j,_),r in zip(L,box([q[3] for q in L])):print(json.dumps(dict(prog=i,seed=z['seed'],k=z['k'],v=j)|r))
if __name__=='__main__':run(*sys.argv[2:])
