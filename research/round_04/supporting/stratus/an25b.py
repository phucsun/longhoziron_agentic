"""Tách phần lợi của quyết định trội; kiểm bất biến của trạng thái ghép; so 'mỗi nhóm một h' với 'cả trạng thái một h'."""
import sys,collections,exec21 as Q,an25 as A
N='∅'
def st(d):
    s={t:{} for t in('cat','item','ord','po')}
    for (t,i,f),v in d.items():
        if v!=N:s[t].setdefault(i,{})[f]=v
    return s
def go(D):
    C=collections.Counter();TOT=0;V=collections.Counter();Gn=collections.Counter()
    for d in D:
        cp={tuple(a):tuple(b) for a,b in d['r']['comp']};com=lambda k:cp.get(k,k);cur,rt=d['cur'],d['rt'];Y=[{**cur,**{tuple(x[:3]):x[3] for x in y}} for y in d['r']['Y']];KS=set(cur)|set(rt)
        for y in Y:KS|=set(y)
        G=collections.defaultdict(list)
        for k in KS:G[com(k)].append(k)
        pk={tuple(g):{tuple(x[:3]):x[3] for x in ch} for g,_,ch in d['r']['pick']};H=lambda a,b:sum(x!=y for x,y in zip(a,b));TOT+=sum(cur.get(k,N)!=rt.get(k,N) for k in KS)
        OUT={m:dict(cur) for m in('f5c','troi','troi_1h','mot','da so')};act=[]
        for g,ks in G.items():
            t=[rt.get(k,N) for k in ks];c=[cur.get(k,N) for k in ks];f=[pk.get(g,{}).get(k,cur.get(k,N)) for k in ks];Z=[[y.get(k,N) for k in ks] for y in Y]
            for m in OUT:OUT[m].update(zip(ks,f))
            if any(v=='\\u22a4' for z in Z for v in z):continue
            U=[];[U.append(z) for z in Z if z not in U];act.append((g,ks,Z,U,c,f));cand=[c,f]+[z for z in U if z not in(c,f)]
            dom=[a for a in cand if all(H(a,z)<=H(c,z) for z in U)];av=lambda a:sum(H(a,z) for z in Z);x=min(dom,key=av)
            OUT['troi'].update(zip(ks,x));OUT['mot'].update(zip(ks,Z[0]));OUT['da so'].update(zip(ks,max(U,key=Z.count)))
            gain=H(f,t)-H(x,t)
            if gain or x!=f:C['nhất trí trong mẫu' if len(U)==1 else 'mẫu bất đồng, vẫn trội']+=gain;Gn['nhất trí' if len(U)==1 else 'bất đồng']+=1
            if len(U)>1 and x==f:Gn['bất đồng, không hành động nào trội f5c']+=1
        # cả trạng thái lấy từ MỘT thế giới h: chỉ nhóm mà h không tệ hơn hiện tại ở mọi h'
        if Y and act:
            best=None
            for i in range(len(Y)):
                sc=0;use=[]
                for g,ks,Z,U,c,f in act:
                    x=Z[i]
                    if all(H(x,z)<=H(c,z) for z in U):use.append((ks,x));sc+=sum(H(c,z)-H(x,z) for z in Z)
                    else:sc-=0
                if best is None or sc>best[0]:best=(sc,use)
            for ks,x in best[1]:OUT['troi_1h'].update(zip(ks,x))
        for m,o in OUT.items():
            V[m,'vp']+=Q.inv(st(o),d['s0'],d['E'])>0;V[m,'gỡ']+=sum(cur.get(k,N)!=rt.get(k,N) for k in KS)-sum(o.get(k,N)!=rt.get(k,N) for k in KS);V[m,'sửa sai']+=sum(o.get(k,N)!=cur.get(k,N) and o.get(k,N)!=rt.get(k,N) for k in KS);V[m,'phá ô đúng']+=sum(cur.get(k,N)==rt.get(k,N)!=o.get(k,N) for k in KS);V[m,'sửa']+=sum(o.get(k,N)!=cur.get(k,N) for k in KS)
    print(len(D),'ca');print('phần lợi (điểm %)',{k:round(100*v/TOT,1) for k,v in C.items()},dict(Gn))
    for m in('f5c','troi','troi_1h','mot','da so'):print(f"{m:8s} gỡ {100*V[m,'gỡ']/TOT:.1f}% | ca vi phạm bất biến {V[m,'vp']} | sửa sai {V[m,'sửa sai']}/{V[m,'sửa']} | phá ô đúng {V[m,'phá ô đúng']}")
if __name__=='__main__':go(sum([A.load(p) for p in sys.argv[1:]],[]))
