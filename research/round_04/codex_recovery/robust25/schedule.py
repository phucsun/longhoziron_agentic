import random
def schedule(seed):
    rng=random.Random(seed)
    for group in 'stable recurring structural gradual abrupt unseen partial dependent outside'.split():
        for i in range(15):
            a,b,c=[3+(i//5+j)%3 for j in range(3)]
            h=[a]*6
            m=a
            if group=='recurring':
                h=[a,a,b,b,c,c]
            if group=='structural':
                h=[0]*6
            if group=='gradual':
                k=i%5
                h=[a]*(6-k)+[b]*k
                m=b if rng.random()<k/4 else a
            if group=='abrupt':
                m=a if i<7 else b
            if group=='unseen':
                h=[b,c]*3
            if group=='dependent':
                h=[]
            if group=='outside':
                m=6+i%2
            yield group,i,h,m,rng.randrange(5),rng.choice([2,3,4,5]),([1] if group=='partial' else [0,1])
