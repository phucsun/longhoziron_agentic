"""Câu 3, 4 (không gọi model). python3 ghep/phanra.py"""
import sys,os,json,ast,zlib,collections,re,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import it_ct as I,cham as C,that
fl,H=C.fl,C.H
def chuan(c):
    """bỏ tên, chú thích, docstring: chỉ còn cấu trúc"""
    t=ast.parse(c);n={}
    for x in ast.walk(t):
        if isinstance(x,(ast.FunctionDef,)) and x.body and isinstance(x.body[0],ast.Expr) and isinstance(x.body[0].value,ast.Constant):x.body=x.body[1:] or [ast.Pass()]
        if isinstance(x,ast.Name):x.id=n.setdefault(x.id,f'v{len(n)}')
        if isinstance(x,ast.arg):x.arg=n.setdefault(x.arg,f'v{len(n)}')
    return t
def L_ast(c):return sum(1 for x in ast.walk(chuan(c)) if not isinstance(x,(ast.Load,ast.Store)))
def L_nen(c):return len(zlib.compress(ast.unparse(chuan(c)).encode(),9))
def L_hang(c):return L_ast(c)*4+sum(math.log2(1+abs(x.value))*2+1 for x in ast.walk(chuan(c)) if isinstance(x,ast.Constant) and isinstance(x.value,(int,float)))
def L_nhanh(c):return sum(isinstance(x,(ast.If,ast.IfExp,ast.BoolOp)) or isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id in('v','max','min') for x in ast.walk(ast.parse(c)))
MS=dict(ast=L_ast,nen=L_nen,hang=L_hang,nhanh=L_nhanh)
def tach(c):
    return {n.name:ast.unparse(n) for n in ast.parse(c).body if isinstance(n,ast.FunctionDef)}
if __name__=='__main__':
    Z=collections.defaultdict(list)
    for z in map(json.loads,open(I.F)):Z[z['cd'],z['seed']].append(z)
    for s in range(1300,1312):
        w=I.ca(s,'ca');r=C.cts([dict(code=that.code(s),s0=w['s0'],E=w['E'])])[0];assert r['bad']==0 and H(fl(r['r']),fl(C.J(w['rt'])))==0,(s,r['bad'])
    print('chương trình thật viết gọn: khớp 12/12, đúng R(0)')
    for cd in('ca','sau'):
        P=[];co=collections.Counter();W=collections.Counter()
        for (c,s),q in sorted(Z.items()):
            if c!=cd:continue
            w=I.ca(s,cd);rt=fl(C.J(w['rt']));q=[z for z in q if z['khop']];e=[H(fl(z['r']),rt) for z in q];co['mọi bản đúng' if not any(e) else 'có bản đúng, có bản sai' if 0 in e else 'KHÔNG bản nào đúng']+=1
            cs=[C.M.Y.code(z) for z in q];T=that.code(s)
            for c_,x in zip(cs,e):
                if x:
                    P.append((s,c_,T,[c2 for c2,y in zip(cs,e) if not y]))
                    # bên ghi nào sai: thay từng hàm bằng hàm thật
                    a=tach(T)
                    for f in('shop','repricer','reorder'):
                        lai=c_+'\n'+a[f];r=C.cts([dict(code=lai,s0=w['s0'],E=w['E'])])[0]
                        if r['r'] and H(fl(r['r']),rt)<x:W[f]+=1
        print(cd,dict(co),'| thay hàm thật làm giảm lỗi, theo bên ghi',dict(W))
        for n,f in MS.items():
            d=[f(b)-f(t) for _,b,t,_ in P];g=[(f(b)-f(x)) for _,b,_,G in P for x in G];print(f'   thước {n:6s}: bản sai DÀI hơn luật thật viết gọn {sum(x>0 for x in d)}/{len(d)}, bằng {sum(x==0 for x in d)} | so với bản LLM đúng cùng ca: dài hơn {sum(x>0 for x in g)}/{len(g)}')
