"""Chấm tệp nối tiếp. python3 ghep/chamnoi.py V0 NHÃN=TỆP ..."""
import sys,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cham as C
from cham import E,M,J,fl,H,N,Q
def nap(fn):return {(z['seed'],z['v']):z for z in map(json.loads,open(C.HERE+'/'+fn))}
if __name__=='__main__':
    V0=int(sys.argv[1]);F={a.split('=')[0]:nap(a.split('=')[1]) for a in sys.argv[2:]};ks=sorted(set.intersection(*[set(f) for f in F.values()]));R=[]
    for s,j in ks:
        v=J(E.nw(M.rules(s)[0],V0+j));cur,rt=fl(v['st']),fl(v['rt']);r=dict(seed=s,v=j,can=H(cur,rt),m={})
        for n,f in F.items():
            z=f[s,j]
            for q in (['MBR','nhat_tri'] if z['kind']=='tv' else ['r']):
                o={tuple(x[:3]):x[3] for x in z['out'][q]} if z['out'].get(q) else dict(cur);K=set(cur)|set(rt)|set(o);g=lambda d,k:d.get(k,N);S={t:{} for t in('ord','po','item','cat')}
                for (t,i,g_),x in o.items():S[t].setdefault(i,{})[g_]=x
                r['m'][n+('' if q=='r' else ' '+q)]=dict(con=H(o,rt),pha=sum(g(cur,k)==g(rt,k)!=g(o,k) for k in K),sai=sum(g(o,k)!=g(cur,k) and g(o,k)!=g(rt,k) for k in K),sua=sum(g(o,k)!=g(cur,k) for k in K),inv=int(Q.inv(S,v['s0'],v['E'])>0))
        R.append(r)
    C.bang(R)
    for n,f in F.items():
        L=[f[k] for k in ks];print(n,'| khớp cả hai nhật ký',sum(z['xong'] for z in L),'| lần gọi',sum(z['goi'] for z in L),'| token vào/ra',sum(z['tin'] for z in L),sum(z['tout'] for z in L),'| có sự thật',sum(z.get('co',0) for z in L),'| một trạng thái',sum(z.get('n')==1 for z in L))
    m=list(R[0]['m']);print('ca sai của từng cách:',{n:[(r['seed'],r['v'],r['m'][n]['con']) for r in R if r['m'][n]['con']][:12] for n in m})
