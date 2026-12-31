from base import *
def stats(f):
 a=rows(f+'.jsonl');print(f,len(a),sum(x['d'] for x in a))
 for k in a[0]['R']:
    print(k,*[round(sum(x['R'][k].get(m,0) for x in a),2) for m in 'errors loss inv broken support early constrained guard'.split()])
if __name__=='__main__':
 for d in [0,1]:
    A=[x for x in rows("fp.jsonl") if x['error']==d]
    print(d,len(A),C(x['k'] for x in A),*[sum(f(x) for x in A) for f in [lambda x:x['raw']>x['distinct'],lambda x:x['prior']==0,lambda x:0<x['prior']<=6,lambda x:x['invalid']>0,lambda x:x['neutral']==x['distinct'],lambda x:x['survive']==0]])
 for f in ['dev','stream']:stats(f)
