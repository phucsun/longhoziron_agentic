"""Nối theo SPEC_JOIN2 (bản của Claude)."""
import re,unicodedata
def canon(s):
    s=unicodedata.normalize('NFKD',str(s));s=''.join(c for c in s if not unicodedata.combining(c)).lower();s=re.sub(r'\([^()]*\)',' ',s);s=' '.join(re.sub(r'[^\w]|_',' ',s).split());return re.sub(r'^(the|a|an) (?=.)','',s)
def head(s):s=re.sub(r'\([^()]*\)',' ',str(s));return canon(s.split(',')[0]) if ',' in s else None
def bad(s):t=re.sub(r'^[\W_]+','',str(s)).lower();return not canon(s) or bool(re.match(r'(none|unknown|unspecified)|not ',t))
def join(plan,rows,aliases=()):
    P={}
    def fd(x):
        while P.get(x,x)!=x:x=P[x]
        return x
    for a,b in aliases:P[fd(canon(a))]=fd(canon(b))
    forms=lambda s:{fd(canon(s))}|({fd(head(s))} if head(s) else set())
    def same(a,b):return fd(canon(a))==fd(canon(b)) or (head(a) and fd(head(a))==fd(canon(b))) or (head(b) and fd(head(b))==fd(canon(a)))
    al={canon(x) for p in aliases for x in p};R={}
    for h,u,v,*_ in rows:
        if not bad(u) and not bad(v):R.setdefault(h,{}).setdefault((canon(u),canon(v),head(u),head(v)),(u,v))
    for p in plan:
        if len(p['refs'])>1:raise ValueError('nhiều tham chiếu')
    A=[{}];cut=None
    for i,p in enumerate(plan,1):
        if not p['refs']:
            t=f" {canon(p['text'])} ";inn=lambda u:len(canon(u))>=3 and any(f' {x} ' in t for x in {canon(u)}|{x for x in al if fd(x)==fd(canon(u))})
            C=[r for r in R.get(i,{}).values() if inn(r[0])];A=[a|{i:c} for a in A for c in C]
        else:A=[a|{i:c} for a in A for c in R.get(i,{}).values() if same(c[0],a[p['refs'][0]][1])]
        if len(A)>200000:raise OverflowError
        if not A:cut=i;break
    k=len(plan);paths={tuple(canon(a[i][1]) for i in range(1,k+1)) for a in A} if cut is None else set();V={}
    for h in R:
        for u,v in R[h].values():V.setdefault((h,canon(u)),set()).add(canon(v))
    return dict(paths=paths,answers={p[-1] for p in paths},cut=cut,conflicts={x for x,v in V.items() if len(v)>1})
