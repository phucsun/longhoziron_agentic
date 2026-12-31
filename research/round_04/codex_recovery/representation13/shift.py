from learn import *
def union_solve(candidates,D,pre,extra,Q,live,read):
    # Disjoint union over identity of an unknown changed writer. All branches
    # retain a single dependency set per writer. Equal weight per consistent structural choice and
    # uniform responses on unseen entries, counting overlapping branches.
    total=Counter()
    for j in range(len(candidates)):
        spaces=[]
        for k,(options,log) in enumerate(zip(candidates,D)):
            if j==k:options=[(s,None) for s in sorted({s for s,t in options})]
            spaces.append(lookup(options,log))
        if not all(spaces):continue
        B=compile_belief(spaces,pre,extra,Q)
        for sig,n in B.items():total[sig]+=n
    if not total:return None,[],0
    calls=[]
    def ask(q):
        calls.append(q);return read(q)
    try:p,_,_=drd(total,live,ask,cap=len(live))
    except KeyError:return None,calls,0
    return p,calls,len({t for t,y in total})
