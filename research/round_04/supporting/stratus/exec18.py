"""EXEC-18 F5 (chứng nhận theo ô, lan TOP). python3 exec17.py dev|c12|e15|e17 P T"""
import sys,json,exec8 as X,exec10 as X10,exec11 as Y,exec12 as X12,exec13 as E,exec13b as B,exec14 as F,exec15 as M
F2=F.SRC.replace('\nmain2()\n','\n');SRC='F2SRC='+repr(F2)+'\n'+open(X.H+'/f3exec.py').read();SRC4='F3SRC='+repr(SRC.replace('\nmain3()\n','\n'))+'\n'+open(X.H+'/f4exec.py').read()
SRC5='import collections\nF4SRC='+repr(SRC4.replace('\nmain4()\n','\n'))+'\n'+open(X.H+'/f5exec.py').read()
def box(J):
    F.SRC=SRC5;return F.box(J)
def jb(z,h,v):
    c=Y.inst(Y.code(z));return dict(code=c,ops=B.ops(c),hist=[[h['s0'],h['E']]],s0=v['s0'],E=v['E'],rt=v['rt'],cur=v['st'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'],cap=400,width=60)
def items(w):
    if w=='dev':
        for i,z in enumerate([z for z in map(json.loads,open(X10.F)) if z['arm']=='PROG' and z['khop']]):
            P=X10.rules(z['seed'])[0];h=X10.clean(X10.world(z['seed']))
            for j in range(20):yield z['seed'],i,j,jb(z,h,E.nw(P,7000+j))
    elif w=='c12':
        P=X12.L3()
        for i,z in enumerate([z for z in map(json.loads,open(X12.F)) if z['ph']=='C' and z['arm']=='PROG' and z['khop']]):
            h=X12.world('C',z['seed'],240,P)
            for j in range(30):yield z['seed'],i,j,jb(z,h,X12.world('C',6000+j,60,P))
    else:
        f,V0=dict(e15=('ep15.jsonl',8000),e17=('ep17.jsonl',9000))[w]
        for i,z in enumerate([z for z in map(json.loads,open(X.H+'/'+f)) if z['khop']]):
            P=M.rules(z['seed'])[0];h=E.nw(P,z['seed'])
            for j in range(20):yield z['seed'],i,j,jb(z,h,E.nw(P,V0+j))
if __name__=='__main__':
    w,p,T=sys.argv[1:];L=list(items(w))[int(p)::int(T)]
    for (s,i,j,_),r in zip(L,box([q[3] for q in L])):print(json.dumps(dict(seed=s,prog=i,v=j)|r))
