import json,sys,statistics as st
from collections import defaultdict
A=defaultdict(lambda: defaultdict(int)); S=defaultdict(list); F=defaultdict(int)
for f in sys.argv[1:]:
    for l in open(f):
        r=json.loads(l)
        if 'ms' in r:
            k=r['cond'],r['method']; S[k]+= [x if x is not None else 1e9 for x in r['ms']]; F[k]+=r['failed']; F[r['cond'],'dis']+=r['disagree']; F['tab',*k]=max(F['tab',*k],r['table'])
        elif 'part' in r:
            for k,v in r.items():
                if isinstance(v,int): A['acyclic',k]['v']+=v
        else:
            for k,v in r.items():
                if isinstance(v,int): A[r['cond'],r['method']][k]+=v
for k,q in A.items():
    if k[0]=='acyclic': print(k[1],q['v'])
    else: print(k[0].ljust(9),k[1].ljust(16),f"coords {q['coords']} commit {q['commit']} ({100*q['commit']/max(1,q['coords']):.1f}%) wrong {q['wrong']} case_wrong {q['case_wrong']}/{q['cases']} full {q['case_full']} refused_contract {q['broken']} changed_right {q['changed_right']}/{q['needs_change']} fail {q['failed']}")
for c in dict.fromkeys(k[0] for k in S): print(c.ljust(14),*(f"{m}:{st.median(v):.1f}|{sorted(v)[int(.9*len(v))]:.1f}{'/F'+str(F[a,m]) if F[a,m] else ''}" for (a,m),v in S.items() if a==c),'dis',F[c,'dis'])
