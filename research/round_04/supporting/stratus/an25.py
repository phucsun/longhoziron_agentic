import pickle,sys,collections,random
def load(p):
    f=open(p,'rb');D=[]
    while 1:
        try:D.append(pickle.load(f))
        except EOFError:return D
N='∅';num=lambda v:isinstance(v,(int,float)) and not isinstance(v,bool)
def l1(a,b):       # mất mát số: khoá trước, 0..1
    if a==b:return 0
    if num(a) and num(b):return min(1,abs(a-b)/max(1,abs(b)))
    return 1
l0=lambda a,b:a!=b
def run(D,verbose=1):
    T=collections.defaultdict(lambda:collections.defaultdict(float));per=collections.defaultdict(list)
    for d in D:
        cp={tuple(a):tuple(b) for a,b in d['r']['comp']};com=lambda k:cp.get(k,k);cur,rt=d['cur'],d['rt'];Y=[{**cur,**{tuple(x[:3]):x[3] for x in y}} for y in d['r']['Y']]
        Y=[{k:v for k,v in y.items()} for y in Y];KS=set(cur)|set(rt)
        for y in Y:KS|=set(y)
        G=collections.defaultdict(list)
        for k in KS:G[com(k)].append(k)
        pk={tuple(g):{tuple(x[:3]):x[3] for x in ch} for g,_,ch in d['r']['pick']}
        for g,ks in G.items():
            t=[rt.get(k,N) for k in ks];c=[cur.get(k,N) for k in ks];f=[pk.get(g,{}).get(k,cur.get(k,N)) for k in ks];Z=[[y.get(k,N) for k in ks] for y in Y];ab=any(v=='\\u22a4' for z in Z for v in z)
            for ln,L in(('0/1',l0),('số',l1)):
                H=lambda a,b:sum(L(x,y) for x,y in zip(a,b));T['tổng'][ln]+=H(c,t);A={'f5c-c':f}
                if ab or not Z:
                    for m in('trội','minimax','trung bình','đa số','một nghiệm'):A[m]=f
                    T['nhóm không hành động được'][ln]+=1
                else:
                    U=[];[U.append(z) for z in Z if z not in U];cnt=[Z.count(z) for z in U];cand=[c,f]+[z for z in U if z not in(c,f)];M=[[H(a,z) for z in U] for a in cand]
                    dom=[i for i in range(len(cand)) if all(M[i][j]<=M[0][j] for j in range(len(U)))];av=lambda i:sum(m*n for m,n in zip(M[i],cnt))/len(Z)
                    A['trội']=cand[min(dom,key=lambda i:(av(i),i))];bst=[min(M[i][j] for i in range(len(cand))) for j in range(len(U))]
                    A['minimax']=cand[min(range(len(cand)),key=lambda i:(max(M[i][j]-bst[j] for j in range(len(U))),av(i)))];A['trung bình']=cand[min(range(len(cand)),key=av)];A['đa số']=U[cnt.index(max(cnt))];A['một nghiệm']=Z[0]
                    T['nhóm hành động được'][ln]+=1;T['  đích thật nằm trong mẫu'][ln]+=t in U;T['  mẫu nhất trí'][ln]+=len(U)==1
                for m,a in A.items():
                    T[m][ln]+=H(c,t)-H(a,t);T[m][ln+' hại']+=max(0,H(a,t)-H(c,t));T[m][ln+' nhóm hại']+=H(a,t)>H(c,t)+1e-9;per[d['seed'],m,ln].append((H(c,t)-H(a,t),H(c,t)))
    if verbose:
        for m,x in T.items():
            if m in('tổng',) or 'nhóm' in m or m[0]==' ':print(m,{k:round(v,1) for k,v in x.items()});continue
            print(f"{m:12s} gỡ 0/1 {100*x['0/1']/T['tổng']['0/1']:.1f}% (nhóm bị hại {x['0/1 nhóm hại']:.0f}) | gỡ số {100*x['số']/T['tổng']['số']:.1f}% (nhóm bị hại {x['số nhóm hại']:.0f}, tổng hại {x['số hại']:.1f})")
    return T,per
if __name__=='__main__':run(sum([load(p) for p in sys.argv[1:]],[]))
