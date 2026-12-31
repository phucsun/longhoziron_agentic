"""Hư hại CÒN LẠI sau f5c + tau theo thành phần: bị chặn ở t0 vì sao (nguyên nhân gốc, truy ngược qua lan truyền TOP trong cùng ca)"""
import pickle,sys,collections
f=open(sys.argv[1],'rb');D=[]
while 1:
    try:D.append(pickle.load(f))
    except EOFError:break
N='∅';C=collections.Counter();TOT=0;typ=collections.Counter()
for d in D:
    cp={tuple(a):tuple(b) for a,b in d['r']['comp']};cur,rt=d['cur'],d['rt'];com=lambda k:cp.get(k,k);KS=set(cur)|set(rt);TOT+=sum(cur.get(k,N)!=rt.get(k,N) for k in KS)
    best={}
    for o in d['r']['f5b']:
        if o is None:continue
        bad={com(tuple(k)) for k in o[1]};S=dict(cur);S.update({tuple(x[:3]):x[3] for x in o[0]})
        for k in KS|set(S):
            if com(k) not in bad and com(k) not in best:best[com(k)]=S
    o=d['r']['f5b'][0];L=o[2] if o else []
    for k in KS:
        g=com(k);v=best.get(g,cur).get(k,N)
        if v==rt.get(k,N):continue
        roots=[l for l in L if any(com(tuple(c))==g for c in l[4])];r=[l for l in roots if l[2]!='lan']
        if r:key=(r[0][1],r[0][2])
        elif roots:
            pr=[l for l in L if l[2]!='lan' and l[0]<roots[0][0]];it=str(g[1]).split('-')[-1];key=('lan từ',pr[0][1],pr[0][2]) if pr else ('lan',)
        else:key=('đã chốt nhưng sai/khác',)
        C[key]+=1;typ[k[0]+'.'+k[2]]+=1
print('còn lại',sum(C.values()),'/',TOT,f'{100*sum(C.values())/TOT:.1f}%')
for k,v in C.most_common():print('  ',k,f'{100*v/TOT:.1f}')
print({k:f'{100*v/TOT:.1f}' for k,v in typ.most_common()})
