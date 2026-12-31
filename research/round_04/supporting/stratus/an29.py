"""THĂM DÒ sau khi xem EXEC-26: khả thi với MỌI h (chỉ hành động khi cả nhóm nhất trí) so với trội. python3 an29.py TT24 TT25 ra.jsonl N"""
import sys,glob,json,random,types,an25 as A
from concurrent.futures import ProcessPoolExecutor
src=open('an26.py').read();K=types.ModuleType('k')
for a,b in(("for nm in('TRỘI',","for nm in('NHẤT TRÍ, nhóm đọc-ghi','TRỘI',"),("            if nm[0]=='T':","            if nm[0]=='N':x=U[0] if len(U)==1 else f\n            elif nm[0]=='T':"),("p='TRỘI, nhóm đọc-ghi (đề xuất)'","p='NHẤT TRÍ, nhóm đọc-ghi'"),("for b in('đọc-ghi, sớm nhất',","for b in('TRỘI, nhóm đọc-ghi (đề xuất)','đọc-ghi, sớm nhất',"),("if __name__=='__main__':","if 0:")):
    assert src.count(a)==1,a;src=src.replace(a,b)
exec(src,K.__dict__)
def one(a):
    p,f=a;D=A.load(f);ks={(d['seed'],d['v']) for d in D};z={(d['seed'],d['v']):d for g in sorted(glob.glob(p+'*.pkl')) for d in A.load(g) if (d['seed'],d['v']) in ks}
    return [K.case(z[d['seed'],d['v']],d,random.Random(0)) for d in D]
if __name__=='__main__':
    with ProcessPoolExecutor(int(sys.argv[4])) as e:R=[r for x in e.map(one,[(sys.argv[1],f) for f in sorted(glob.glob(sys.argv[2]+'*.pkl'))]) for r in x]
    open(sys.argv[3],'w').write('\n'.join(json.dumps(r) for r in R));K.bang(R)
