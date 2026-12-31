"""Chạy an26.case song song theo mảnh, rồi in bang() y như an26. python3 an26p.py TT24 TT25 ra.jsonl"""
import sys,glob,json,random,an26 as K,an25 as A
from concurrent.futures import ProcessPoolExecutor
def one(a):
    p24,f=a;D=A.load(f);D=list(D);ks={(d['seed'],d['v']) for d in D};z={(d['seed'],d['v']):d for g in sorted(glob.glob(p24+'*.pkl')) for d in A.load(g) if (d['seed'],d['v']) in ks}
    return [K.case(z[d['seed'],d['v']],d,random.Random(d['seed']*100+d['v'])) for d in D]
if __name__=='__main__':
    with ProcessPoolExecutor(8) as e:R=[r for x in e.map(one,[(sys.argv[1],f) for f in sorted(glob.glob(sys.argv[2]+'*.pkl'))]) for r in x]
    open(sys.argv[3],'w').write('\n'.join(json.dumps(r) for r in R));K.bang(R)
