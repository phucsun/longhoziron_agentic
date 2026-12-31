"""Chẩn đoán: mỗi ô bị đổi thuộc loại nào? python3 an27.py TT24 TT25. Loại theo MẪU V: nhất trí | chắc chắn đang sai nhưng chưa biết giá trị đúng | có thể đang đúng. Kèm sai số số học."""
import sys,glob,collections,random,types,an25 as A
from concurrent.futures import ProcessPoolExecutor
K=types.ModuleType('k');src=open('an26.py').read();a="return dict(seed=d['seed'],v=d['v'],m=r)";assert a in src
exec(src.replace(a,"return out,Y,cur,rt").replace("if __name__=='__main__':","if 0:"),K.__dict__)
# dữ liệu lưu chuỗi 6 ký tự; bản đầu so nhầm với ký tự đơn (Codex 92)
N='∅';TOP=K.TOP;MS=('đọc-ghi, sớm nhất','TRỘI, nhóm đọc-ghi (đề xuất)','đa số, nhóm đọc-ghi','một nghiệm, nhóm đọc-ghi')
def one(a):
    p,f=a;D=A.load(f);ks={(d['seed'],d['v']) for d in D};z={(d['seed'],d['v']):d for g in sorted(glob.glob(p+'*.pkl')) for d in A.load(g) if (d['seed'],d['v']) in ks};T=collections.Counter()
    for d in D:
        out,Y,cur,rt=K.case(z[d['seed'],d['v']],d,random.Random(0))
        for m in MS:
            o=out[m][0]
            for k in set(o)|set(cur)|set(rt):
                c,x,t=cur.get(k,N),o.get(k,N),rt.get(k,N);T['hư hại']+=(c!=t) if m==MS[0] else 0
                if x==c:continue
                Zk={y.get(k,N) for y in Y};q='có ⊤' if TOP in Zk else 'nhất trí' if len(Zk)==1 else 'chắc sai, chưa rõ giá trị' if c not in Zk else 'có thể đang đúng'
                T[m,q,'đổi']+=1;T[m,q,'đúng']+=x==t;T[m,q,'phá']+=c==t;T[m,q,'sai→sai khác']+=c!=t and x!=t
                if A.num(c) and A.num(x) and A.num(t):T[m,q,'số tệ hơn']+=abs(x-t)>abs(c-t)
    return T
if __name__=='__main__':
    T=collections.Counter()
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 6) as e:
        for t in e.map(one,[(sys.argv[1],f) for f in sorted(glob.glob(sys.argv[2]+'*.pkl'))]):T+=t
    print('hư hại (ô)',T['hư hại'])
    for m in MS:
        print(m)
        for q in('nhất trí','chắc sai, chưa rõ giá trị','có thể đang đúng','có ⊤'):print(f'   {q:28s}',{x:T[m,q,x] for x in('đổi','đúng','phá','sai→sai khác','số tệ hơn')})
