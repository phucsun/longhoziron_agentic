"""THĂM DÒ: F1/F2 trên chương trình EXEC-12 C. python3 c12_f2.py P T site|hang"""
import sys,json,exec12 as M,exec11 as Y,exec13 as E,exec13b as B,exec14 as F
p,T,mode=sys.argv[1:]
if mode=='hang':   # khoá ngưỡng = (vị trí, giá trị vế phải): mỗi hằng số một độ dịch riêng. Bảo thủ: vế phải là trường trạng thái cũng bị tách.
    t=E.SRC
    for x,y in (("    def g(k,a,b,op):\n","    def g(k,a,b,op):\n        if isinstance(b,(int,float)) and op not in('min','max'):k=k+'#'+str(b)\n"),("for k,op in ops.items():\n","for k,op in {**ops,**{q:ops[q.split('#')[0]] for q in box}}.items():\n")):
        assert t.count(x)==1,x;t=t.replace(x,y)
    E.SRC=t;F.SRC='SETEXEC='+repr(t.split("if __name__=='__main__'")[0])+'\n'+open(M.X.H+'/f2exec.py').read()
P=M.L3();L=[]
for i,z in enumerate([z for z in map(json.loads,open(M.F)) if z['ph']=='C' and z['arm']=='PROG' and z['khop']]):
    h=M.world('C',z['seed'],240,P);c=Y.inst(Y.code(z))
    for j in range(30):v=M.world('C',6000+j,60,P);L.append((i,z,j,dict(code=c,ops=B.ops(c),hist=[[h['s0'],h['E']]],s0=v['s0'],E=v['E'],rt=v['rt'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'],cap=400,width=60)))
L=L[int(p)::int(T)]
for (i,z,j,_),r,o in zip(L,F.box([q[3] for q in L]),E.srun([q[3] for q in L])):r.pop('cells',0);print(json.dumps(dict(prog=i,seed=z['seed'],v=j)|r|dict(F1=o)))
