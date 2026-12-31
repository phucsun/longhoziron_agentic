"""Separate policy interface for response-program experiments."""
from active import *
import random,time

METHODS='A passive direct enum synthesis random IG QBC MI EC2 frequency DRD B oracle'.split()

def choose(method,es,rows,k,r,menu,read,seed,oracle=None,allow=False):
    start=time.process_time_ns()
    # All feasible programs retained for B. A drops cross-window history.
    if method=='oracle':
        raws=oracle()
    else:
        raws=compatible(GRAMMAR if method=='A' else es,rows,k)
    worlds=[(v[r],v+(u,)) for e,a,u,v in raws]
    selector=method
    if method=='synthesis' and raws:
        # Occam baseline: one shortest expression, preserve its unknown local parameters.
        key=lambda e:(str(e).count('('),repr(e))
        best=min((e for e,_,_,_ in raws),key=key)
        worlds=[(v[r],v+(u,)) for e,a,u,v in raws if e==best]
        selector='enum'
    if method=='frequency':
        # Frequency of assignments within the current version space, stop on unanimity.
        selector='enum'
    if method in ('oracle','A'):selector='B'
    if method=='passive':selector='passive'
    pred,log=decide(worlds,menu,read,selector,k,random.Random(seed),ref=r,allow_reference=allow)
    log.update(us=round((time.process_time_ns()-start)/1e3,2),plan=pred,syntax=len(set(t[0] for t in raws)))
    return log
