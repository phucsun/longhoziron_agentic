"""Mức chứng thực theo QUYẾT ĐỊNH: gắn đầu dò vào mọi điều kiện (if, biểu thức điều kiện, vế and/or, điều kiện trong comprehension, while) và lựa chọn của max/min.
Mức của một lần gọi = số lần gọi trong nhật ký có cùng (đầu dò, kết quả) hiếm nhất mà nó dùng. Không phụ thuộc cách xuống dòng. Không dùng luật thật."""
import ast,json,sys,subprocess
class Do(ast.NodeTransformer):
    def __init__(s):s.n=0
    def p(s,x):
        if isinstance(x,ast.BoolOp):x.values=[s.p(v) for v in x.values];return x
        if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not):x.operand=s.p(x.operand);return x
        s.n+=1;return ast.Call(ast.Name('_p',ast.Load()),[ast.Constant(s.n),x],[])
    def generic_visit(s,x):
        super().generic_visit(x)
        if isinstance(x,(ast.If,ast.IfExp,ast.While)):x.test=s.p(x.test)
        if isinstance(x,ast.comprehension):x.ifs=[s.p(i) for i in x.ifs]
        if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id in('max','min') and len(x.args)>1 and not x.keywords and not any(isinstance(a,ast.Starred) for a in x.args):
            s.n+=1;return ast.Call(ast.Name('_m',ast.Load()),[ast.Constant(s.n),ast.Constant(x.func.id),*x.args],[])
        return x
def do(code):
    t=Do().visit(ast.parse(code));return ast.unparse(ast.fix_missing_locations(t))
VET='''import json,sys,copy
d=json.load(sys.stdin);L=set()
def _p(i,x):
    L.add((i,int(bool(x))));return x
def _m(i,f,*a):
    v=(max if f=="max" else min)(a);L.add((i,1000+a.index(v)));return v
g={"_p":_p,"_m":_m};exec(d["code"],g)
def put(s,W):
    for t,i,f,v in W:s.setdefault(t,{}).setdefault(i,{})[f]=v
def go(skip):
    s=copy.deepcopy(d["s0"]);o=[]
    for e in d["E"]:
        w=e["writer"]
        if w=="agent" and skip:continue
        if w in("user","agent"):i=e["input"];put(s,[[i["table"],i["id"],i["field"],i["value"]]]);continue
        pre=copy.deepcopy(s);L.clear();W=[list(q) for q in g[w](copy.deepcopy(s),dict(id=e["id"],writer=w,input=copy.deepcopy(e["input"])))]
        o.append(dict(id=e["id"],w=w,L=sorted(map(list,L)),W=W,s=pre));put(s,W if skip else e["writes"])
    return o
print(json.dumps([go(False),go(True)]))'''
def vet(code,w):
    r=subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',VET],input=json.dumps(dict(code=do(code),s0=w['s0'],E=w['E'])),capture_output=True,text=True,timeout=60);assert not r.returncode,r.stderr[-300:];return json.loads(r.stdout)
def muc(code,w):
    """{id: mức} cho MỌI lần gọi phản thực; lần gọi có trạng thái đọc trùng hệt lúc thật thì nhật ký đã trả lời: mức vô hạn"""
    A,B=vet(code,w);n={}
    for a in A:
        for q in a['L']:n[a['w'],tuple(q)]=n.get((a['w'],tuple(q)),0)+1
    nw={};T={a['id']:a for a in A}
    for a in A:nw[a['w']]=nw.get(a['w'],0)+1
    doc=lambda b:{k:v for k,v in b['s'].items() if k in('item','cat')}
    return {b['id']:(1e9 if doc(b)==doc(T[b['id']]) else min([n.get((b['w'],tuple(q)),0) for q in b['L']] or [nw.get(b['w'],0)])) for b in B}
if __name__=='__main__':
    import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    import doi,it_ct as I,phanra,re
    a=b=c=0
    class V(ast.NodeTransformer):      # đổi văn phong giữ nghĩa: if một dòng gán <-> biểu thức điều kiện
        def visit_If(s,x):
            s.generic_visit(x)
            if len(x.body)==1 and not x.orelse and isinstance(x.body[0],ast.Assign) and len(x.body[0].targets)==1 and isinstance(x.body[0].targets[0],ast.Name):y=x.body[0];return ast.Assign(y.targets,ast.IfExp(x.test,y.value,ast.Name(y.targets[0].id,ast.Load())),lineno=1)
            return x
    for s in I.SD:
        for cd in('ca','sau'):
            w=I.ca(s,cd);h=doi.h0(s,cd);h2=ast.unparse(ast.fix_missing_locations(V().visit(ast.parse(h))));m,m2=muc(h,w),muc(h2,w);k={x['id']:x['ct'] for x in doi.chungthuc(h,w)};k2={x['id']:x['ct'] for x in doi.chungthuc(h2,w)};a+=len(m);b+=sum(m[i]!=m2[i] for i in m);c+=sum(k.get(i)!=k2.get(i) for i in set(k)|set(k2))
    print('đổi văn phong giữ nghĩa:',a,'lần gọi | mức theo quyết định đổi',b,'| mức theo dòng (cũ) đổi',c)
