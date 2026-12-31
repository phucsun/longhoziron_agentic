"""Synthesize dependencies and context equivalences from labelled observational traces."""
from represent import *
from collections import Counter
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ident12'))
from worlds import drd
def key(scope,row):
    return tuple(row[j] for j in scope)
def infer(traces,allow_lag=True):
    # A difference set is a constraint, never a proof that unchanged pairs are equivalent.
    width=len(traces[0][0][0])
    axes=range(width if allow_lag else width-1)
    found=[]
    for n in (1,2):
        for scope in combinations(axes,n):
            E=graph(traces,scope)
            if E is None:continue
            for table in partitions(n,E,3):found.append((scope,table))
    return found
def token(model,row):
    scope,table=model
    z=key(scope,row)
    return z if table is None else table[z]
def lookup(models,D):
    valid=[]
    for m in models:
        known={}
        if all(known.setdefault(token(m,x),v)==v for x,v in D):
            valid.append((m,known))
    return valid
def conditional(models,row,qs):
    # Count distinct table assignments by their projections on the used coordinates.
    C=Counter()
    for m,D in models:
        indices=[token(m,z) for z in [row]+qs]
        holes=list(dict.fromkeys(k for k in indices if k not in D))
        for v in product(range(3),repeat=len(holes)):
            state=D|dict(zip(holes,v))
            C[tuple(state[k] for k in indices)]+=3**(len(qs)+1-len(v))
    return C
def compile_belief(spaces,pre,extra,queries):
    B=Counter()
    def visit(j,path,ans,wt):
        if j==len(spaces):
            B[(path,ans)]+=wt;return
        row=tuple([pre]+list(path)+list(extra))
        for response,n in conditional(spaces[j],row,queries[j]).items():
            visit(j+1,path+(response[0],),ans+response[1:],wt*n)
    visit(0,(),(),1)
    return B
def solve(spaces,pre,extra,queries,live,read):
    if not all(spaces):return None,[],0
    B=compile_belief(spaces,pre,extra,queries)
    calls=[]
    def ask(q):
        calls.append(q)
        return read(q)
    try:p,_,_=drd(B,live,ask,cap=len(live))
    except KeyError:return None,calls,0
    return p,calls,len({t for t,y in B})
