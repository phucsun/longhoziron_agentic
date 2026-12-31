"""Bộ gộp là phép nối: công của từng bộ = R(T)-R(T\\t), tính bằng mã. Từ bảng thật jr1 (không gọi model). Đếm: bao nhiêu câu có thưởng khác 0 (tín hiệu), bao nhiêu bộ được công, bộ được công có đúng giá trị vàng trung gian không."""
import json,sys,re;sys.path[:0]=['../actions','../verify'];import joinlib as J,ur1 as U
Z=json.load(open(f"jr1_{sys.argv[1]}.json"));D={r['id']:r for r in U.D}
def ans(H,T):
    k=len(H);A=[{}]
    for i in range(1,k+1):
        rf=[int(x) for x in re.findall(r'#(\d+)',H[i-1]['q'])];A=[a|{i:t} for a in A for t in T if t[0]==i and (not rf or any(U.same(t[1],a[x][2]) for x in rf))][:20000]
    return A
ok=lambda p,G:any(U.same(p,g) and len(J.key(p).split())<=len(J.key(g).split())+3 for g in G)
n=s=c=g=tot=amb=dup=0
for z in Z:
    H=D[z['id']]['hops'];T=[tuple(t) for t in z['T']];A=ans(H,T);k=len(H);P=[a for a in A if ok(a[k][2],z['G'])];r=len(P)/len(A) if A else 0;tot+=len(T);n+=1;s+=r>0;amb+=len({J.key(a[k][2]) for a in A})>1
    for t in set(T):
        B=[a for a in A if t not in a.values()];r2=sum(ok(a[k][2],z['G']) for a in B)/len(B) if B else 0
        if r-r2>1e-9:c+=1;g+=U.same(t[2],H[t[0]-1]['a'])
        elif r and any(t in a.values() for a in P):dup+=1
    print(z['id'][:24],'bộ',len(T),'đường',len(A),'đường ra đáp án đúng',len(P))
print('câu',n,'có tín hiệu thưởng',s,'nối ra nhiều đáp án',amb,'| bộ',tot,'được công dương',c,'trong đó đúng giá trị vàng',g,'| nằm trên đường đúng mà công <=0',dup)
