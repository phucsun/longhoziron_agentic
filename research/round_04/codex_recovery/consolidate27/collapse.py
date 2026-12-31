"""Post-lock equality test for unit requests; no new benchmark."""
from policy import choose
n=0
for H in range(2,13):
    for L in range(1,H):
        for N in range(H+1):
            for size in range(1,10):
                events=tuple(int(N+j<L) for j in range(size))
                a=sum(events)
                for msg in (False,True):
                    used=N+a if msg and a<size else None
                    plan=choose('plan27',H,L,0,True,events,used,None)
                    assert plan
                    bound=min(size-a,H-(L if used is None else used))
                    assert plan[0]==bound
                    assert a+min(H-N-a,bound)==min(size,H-N)
                    n+=1
print(n)
