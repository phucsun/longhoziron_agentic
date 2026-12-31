import csv,sys,numpy as np
rng=np.random.default_rng(5)
rows=list(csv.DictReader(open(sys.argv[1])))
def f(X):  # exact over trial orderings: flag uses 1 trial/arm, check uses other 2 trials/arm
    out=[]
    for sgn in(0,1):
        a=X[:,0] if sgn==0 else 3-X[:,0]; b=X[:,1] if sgn==0 else 3-X[:,1]
        w=(a/3)*((3-b)/3)                       # P(flag): control pass, skill fail (or reverse for gains)
        d=(a-1)/2-(b)/2                         # held-out drop given flagged trials removed
        conf=((a-1)/2)*((3-b-1)/2)              # P(flag repeats on a fresh held-out pair)
        out+= [ (w*d).sum()/w.sum(), (w*conf).sum()/w.sum(), (w*(d<=0)).sum()/w.sum()]
    return out
for m in('gemini-3.5-flash','minimax-m3'):
    T={}
    for r in rows:
        if r['model']==m and int(r['selected_trials'])==3: T.setdefault(r['task'],{})[r['mode']]=int(r['pass_trials'])
    X=np.array([(v['without'],v['with']) for v in T.values() if len(v)==2],float)
    s=f(X); b=np.array([f(X[rng.integers(0,len(X),len(X))]) for _ in range(4000)])
    for k,l in enumerate(['reg: held-out mean drop','reg: P(repeat)','reg: held-out drop<=0','gain: held-out mean rise','gain: P(repeat)','gain: held-out rise<=0']): print(m,l,'%.3f [%.3f,%.3f]'%(s[k],*np.nanpercentile(b[:,k],[2.5,97.5])))
