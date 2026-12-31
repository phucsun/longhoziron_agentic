import json,numpy as np
def ess(L,tau=1):
    L=L/tau; W=np.exp(L-L.max(0)); W=W/W.mean(0); return (W.sum(1)**2/(W**2).sum(1)), W
for fmt in ['slot','free']:
    a=[];b=[];c=[];off=[]
    for l in open('ess.jsonl'):
        r=json.loads(l)
        if r['fmt']!=fmt: continue
        U=np.array(r['U']);Lo=np.array(r['L']); a+=list(ess(U)[0]); b+=list(ess(Lo)[0]); c+=list(ess(U,3)[0])
        G=len(U); d=np.diag(U)[None,:]-U; off+=list(d[~np.eye(G,dtype=bool)])
    if a: print(fmt,'n',len(a),'ESS upper-bound lik: median %.2f mean %.2f | lower: median %.2f mean %.2f | tempered tau=3 median %.2f'%(np.median(a),np.mean(a),np.median(b),np.mean(b),np.median(c)),'| logratio own-other quantiles',np.round(np.quantile(off,[.1,.25,.5,.75,.9]),1))
