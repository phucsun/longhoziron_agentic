import random,itertools;from joinlib import *
def ref(plan,T):   # tham chiếu độc lập: vét cạn mọi bộ ba dòng
    k=len(plan);R=set()
    for c in itertools.product(*[[t for t in T if t[0]==i+1] for i in range(k)]):
        if any(not key(x) or key(x) in NONE for t in c for x in t[1:3]):continue
        if all((key(c[i][1])==key(p['const'])) if not p['refs'] else all(key(c[i][1])==key(c[r-1][2]) for r in p['refs']) for i,p in enumerate(plan)):R.add(key(c[-1][2]))
    return sorted(R)
R=random.Random(0);V=['Ann','ann.','The Bay','Bay','Bay Hill','','Unknown','X','Y','Z'];n=0
for _ in range(4000):
    k=R.randint(1,4);plan=[dict(refs=[],const=R.choice(V[:5]))]+[dict(refs=sorted(R.sample(range(1,i+1),R.randint(1,min(2,i)))),const=None) for i in range(1,k)];T=[(R.randint(1,k),R.choice(V),R.choice(V)) for _ in range(R.randint(0,9))]
    a=answers(plan,T);assert a==ref(plan,T),(plan,T,a,ref(plan,T));S=T[:];R.shuffle(S);assert answers(plan,S)==a==answers(plan,T+T);assert (cut(plan,T) is None)==bool(a);n+=bool(a)
P=[dict(refs=[],const='The Glass Garden'),dict(refs=[1],const=None)]
assert answers(P,[(1,'Garden','G'),(2,'G','River N')])==[];assert answers(P,[(1,'The Glass Garden',''),(2,'','River Foo')])==[]
assert parse('| 1 | A | b |\n- 2 | c | d\n1 or 2 | x | y\n9 | a | b\n1 | a | NONE',2)==[(1,'A','b'),(2,'c','d')]
print('ĐẠT',n,'ca nối được trong 4000')
