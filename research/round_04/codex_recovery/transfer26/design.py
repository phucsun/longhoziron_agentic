import random
def cases(seed):
    rng=random.Random(seed)
    for group in 'stable recurring structural parameter unseen partial hidden long violated'.split():
        for i in range(12):
            # Tables evaluated at x=1..4. New nonlinear profiles withheld from DEV.
            k=rng.randint(1,3)
            profiles=[[min(4,(x+k-1)//k) for x in range(1,5)],
                      [min(4,max(0,2*x-k)) for x in range(1,5)],
                      [min(4,x+k) for x in range(1,5)],
                      [int(x>=k)*3 for x in range(1,5)]]
            offsets=rng.sample(range(3),3)
            hist=[]
            for j in range(12):
                p=0 if group=='stable' else rng.randrange(2)
                b=0 if group=='stable' else rng.randrange(2)
                hist.append((p,b,rng.randint(1,4),rng.randrange(4),rng.randrange(2) if group in ('hidden','violated') else 0))
            p={'recurring':1,'structural':2,'unseen':3}.get(group,0)
            b=2 if group=='parameter' else 0
            yield group,profiles,offsets,hist,p,b,rng.randint(2,4),rng.randrange(4),12 if group=='long' else 1
