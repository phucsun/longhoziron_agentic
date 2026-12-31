"""Integer difference bounds. D[i,j] is an upper bound on potential j minus i."""
def project(bounds, keep):
    nodes=list(dict.fromkeys(v for i,j,lo,hi in bounds for v in (i,j)))
    d={(i,j):0 if i==j else float('inf') for i in nodes for j in nodes}
    for i,j,lo,hi in bounds:
        d[i,j]=min(hi,d[i,j])
        d[j,i]=min(-lo,d[j,i])
    for k in nodes:
        for i in nodes:
            for j in nodes:
                d[i,j]=min(d[i,j],d[i,k]+d[k,j])
    if any(d[i,i]<0 for i in nodes):
        return None
    return {(i,j):d[i,j] for i in keep for j in keep}

def pairs(bounds,base,ref,current):
    d=project(bounds,[base,ref,current])
    if d is not None:
        for r in range(-d[ref,base],1+d[base,ref]):
            for f in range(-d[current,base],1+d[base,current]):
                if -d[current,ref]<=f-r<=d[ref,current]:
                    yield r,f
