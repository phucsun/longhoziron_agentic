"""EXEC-26: mọi đối thủ, cùng ca, cùng đích cố định R(0). python3 an26.py TIỀN_TỐ_e24 TIỀN_TỐ_e25 [ra.jsonl]. Luật thật chỉ dùng để chấm và cho hàng 'tiên tri'."""
import sys,glob,collections,json,random,exec21 as Q,exec15 as M,exec24 as Z,an25 as A
from an25b import st
N='∅';TOP='\\u22a4';H=lambda a,b:sum(x!=y for x,y in zip(a,b))
def case(z,d,rng):
    P=M.rules(d['seed'])[0];cp={tuple(a):tuple(b) for a,b in d['r']['comp']};com=lambda k:cp.get(k,k);cur,rt,s0,E=d['cur'],d['rt'],d['s0'],d['E'];Y=[{**cur,**{tuple(x[:3]):x[3] for x in y}} for y in d['r']['Y']];T=z['r']['T']
    KS=set(cur)|set(rt)
    for y in Y:KS|=set(y)
    ST={}
    for m in('f5b','mien','mot'):
        ST[m]=[]
        for o in z['r'][m]:
            if o is None:ST[m].append(None);continue
            S=dict(cur);S.update({tuple(x[:3]):x[3] for x in o[0]});ST[m].append(({tuple(k) for k in o[1]},S));KS|=set(S)|{tuple(k) for k in o[1]}
    G=collections.defaultdict(list)
    for k in KS:G[com(k)].append(k)
    act={g:0 for g in G};out={};tp={}
    def byt(m,rule,grp=None):
        """rule chọn chỉ số t trong các t mà cả nhóm xác định; grp: gộp thành phần"""
        o=dict(cur);tt={};GG=collections.defaultdict(list)
        for g in G:GG[grp(g) if grp else g].append(g)
        for gs in GG.values():
            ks=[k for g in gs for k in G[g]];F=[i for i,x in enumerate(ST[m]) if x and not any(k in x[0] for k in ks)]
            if F:
                i=rule(F,ks,m)
                for k in ks:o[k]=ST[m][i][1].get(k,N)
                for g in gs:tt[g]=T[i]
        return o,tt
    first=lambda F,ks,m:F[0]
    # gộp qua ĐỌC: mọi thành phần mà một đơn vị đọc hoặc ghi
    par={}
    def fd(x):
        par.setdefault(x,x)
        while par[x]!=x:x=par[x]
        return x
    it=[k for k in cp if k[0]=='item']
    for e in E:
        if e['writer']=='shop':
            for k in it:
                if k[1]==e['input']['item']:par[fd(com(k))]=fd(com(('ord',e['input']['order'],'total')))
        elif e['writer'] in('repricer','reorder'):
            for k in it:
                for k2 in it:
                    if k[1]==k2[1]:par[fd(com(k))]=fd(com(k2))
    out['điểm chụp cố định (STRATUS)']=(Q.fl(Q.X.copy.deepcopy(pre(P,s0,E))),{})
    out['phản thực cố định R(0), một nghiệm']=({**cur,**ST['mot'][0][1],**{k:cur.get(k,N) for k in ST['mot'][0][0]}} if ST['mot'][0] else dict(cur),{g:T[0] for g in G})
    b,S=ST['f5b'][0] if ST['f5b'][0] else (KS,cur);out['từng ô']=({k:(S.get(k,N) if k not in b else cur.get(k,N)) for k in KS},{})
    out['đồng ghi, hai thời điểm']=byt('f5b',lambda F,ks,m:0 if F[0]==0 else F[-1])
    out['đọc-ghi, sớm nhất']=byt('f5b',first,fd);out['một τ chung']=byt('f5b',first,lambda g:0)
    out['τ sớm nhất (f5c)']=byt('f5b',first);out['τ muộn nhất']=byt('f5b',lambda F,ks,m:F[-1]);out['τ ngẫu nhiên khả thi']=byt('f5b',lambda F,ks,m:rng.choice(F))
    out['τ tiên tri (f5c)']=byt('f5b',lambda F,ks,m:min(F,key=lambda i:H([ST[m][i][1].get(k,N) for k in ks],[rt.get(k,N) for k in ks])))
    out['τ sớm nhất (EXEC-23)']=byt('mien',first)
    base,bt=out['τ sớm nhất (f5c)']
    b2,bt2=out['đọc-ghi, sớm nhất'];G2=collections.defaultdict(list);C2=collections.defaultdict(list)
    for g,ks in G.items():G2[fd(g)]+=ks;C2[fd(g)].append(g)
    for nm in('TRỘI','đa số','minimax regret','một nghiệm cùng cổng','TRỘI, nhóm đọc-ghi (đề xuất)','đa số, nhóm đọc-ghi','một nghiệm, nhóm đọc-ghi'):
        rw='đọc-ghi' in nm;base,bt_=(b2,bt2) if rw else (out['τ sớm nhất (f5c)'])
        o=dict(base);tt=dict(bt_)
        for g,ks in (G2 if rw else G).items():
            Zz=[tuple(y.get(k,N) for k in ks) for y in Y]
            if not Zz or any(TOP==v for zz in Zz for v in zz):continue
            c=tuple(cur.get(k,N) for k in ks);f=tuple(base.get(k,N) for k in ks);U=list(dict.fromkeys(Zz));cnt=collections.Counter(Zz);cand=list(dict.fromkeys([c,f]+U));av=lambda a:sum(n*H(a,u) for u,n in cnt.items())
            if nm[0]=='T':x=min((a for a in cand if all(H(a,u)<=H(c,u) for u in U)),key=av)
            elif nm[:2]=='đa':x=max(U,key=cnt.get)
            elif nm[0]=='m' and nm[1]=='i':bs={u:min(H(a,u) for a in cand) for u in U};x=min(cand,key=lambda a:(max(H(a,u)-bs[u] for u in U),av(a)))
            else:x=Zz[0]
            o.update(zip(ks,x))
            if x!=f:
                for g3 in(C2[g] if rw else [g]):tt[g3]=T[0]
        out[nm]=(o,tt)
    out['tiên tri R(0)']=(dict(rt),{});out['không sửa']=(dict(cur),{})
    # chấm
    W={};ft=Q.fut(P,st(rt),d['v']);ff=lambda s:Q.fl(s);r={}
    TW=lambda t:W.setdefault(t,Z.tworld(P,s0,E,t)[1])
    for m,(o,tt) in out.items():
        o={k:v for k,v in o.items() if v!=N};al=set(o)|set(cur)|set(rt);g_=lambda a,k:a.get(k,N)
        fu=Q.fut(P,st(o),d['v']);fo=None
        if fu:a,b=ff(fu),ff(ft);fo=(sum(a.get(k,N)!=b.get(k,N) for k in set(a)|set(b)),sum(all(a.get(('ord',x,f),N)==b.get(('ord',x,f),N) for f in('status','total')) for x in ft['ord'] if int(x[1:])>=500),sum(int(x[1:])>=500 for x in ft['ord']))
        cf=0;nc=0
        if tt:      # xung đột mặt ghép: đơn vị của thành phần A đọc ô của thành phần B, hai thế giới đã chọn cho giá trị đọc khác nhau
            for e in E:
                if e['writer']!='shop':continue
                a=com(('ord',e['input']['order'],'total'))
                for k in it:
                    if k[1]==e['input']['item'] and com(k)!=a and a in tt and com(k) in tt and tt[a]!=tt[com(k)]:nc+=1;cf+=TW(tt[a])[e['id']].get(k)!=TW(tt[com(k)])[e['id']].get(k)
        r[m]=dict(can=sum(g_(cur,k)!=g_(rt,k) for k in al),con=sum(g_(o,k)!=g_(rt,k) for k in al),sua=sum(g_(o,k)!=g_(cur,k) for k in al),sai=sum(g_(o,k)!=g_(cur,k) and g_(o,k)!=g_(rt,k) for k in al),pha=sum(g_(cur,k)==g_(rt,k)!=g_(o,k) for k in al),inv=int(Q.inv(st(o),s0,E)>0),hai=sum(H([o.get(k,N) for k in ks],[rt.get(k,N) for k in ks])>H([cur.get(k,N) for k in ks],[rt.get(k,N) for k in ks]) for ks in G.values()),fut=fo and fo[0],don=fo and fo[1],ndon=fo and fo[2],xd=int(cf>0))
    return dict(seed=d['seed'],v=d['v'],m=r)
def pre(P,s0,E):
    s=Q.X.copy.deepcopy(s0)
    for e in E:
        if e['writer']=='agent':return s
        Q.X.put(s,P[e['writer']](s,e))
def bang(R,B=1000):
    S=sorted({r['seed'] for r in R});g=collections.defaultdict(list)
    for r in R:g[r['seed']].append(r)
    q=random.Random(0);BS=[q.choices(S,k=len(S)) for _ in range(B)];sm=lambda ss,m,k:sum((r['m'][m][k] or 0) for s in ss for r in g[s])
    rate=dict(go=lambda ss,m:100*(1-sm(ss,m,'con')/sm(ss,m,'can')),sai=lambda ss,m:100*sm(ss,m,'sai')/max(1,sm(ss,m,'sua')),pha=lambda ss,m:100*sm(ss,m,'pha')/sm(ss,m,'can'),inv=lambda ss,m:100*sm(ss,m,'inv')/sum(len(g[s]) for s in ss),tl=lambda ss,m:100*(1-sm(ss,m,'fut')/max(1,sm(ss,'không sửa','fut'))),don=lambda ss,m:100*sm(ss,m,'don')/max(1,sm(ss,m,'ndon')),xd=lambda ss,m:100*sm(ss,m,'xd')/sum(len(g[s]) for s in ss))
    ci=lambda f:(lambda v:f'{f(S):.1f} [{v[int(.025*B)]:.1f};{v[int(.975*B)-1]:.1f}]')(sorted(f(b) for b in BS))
    print(len(R),'ca,',len(S),'cơ chế');print(f"{'':36s}gỡ hư hại % | sửa sai % | phá ô đúng (% hư hại gốc) | nhóm bị hại | ca vi phạm BB % | xung đột mặt ghép % | gỡ sau 30 sk % | đơn mới đúng %")
    for m in R[0]['m']:print(f"{m:36s}"+' | '.join([ci(lambda b:rate['go'](b,m)),f"{rate['sai'](S,m):.1f}",f"{rate['pha'](S,m):.1f}",str(sm(S,m,'hai')),f"{rate['inv'](S,m):.1f}",f"{rate['xd'](S,m):.1f}",f"{rate['tl'](S,m):.1f}",f"{rate['don'](S,m):.1f}"]))
    p='TRỘI, nhóm đọc-ghi (đề xuất)'
    for b in('đọc-ghi, sớm nhất','τ sớm nhất (f5c)','một nghiệm, nhóm đọc-ghi','đa số, nhóm đọc-ghi','TRỘI','từng ô','đồng ghi, hai thời điểm','phản thực cố định R(0), một nghiệm','τ sớm nhất (EXEC-23)'):
        print('Δ',p,'−',b,'|',' | '.join(k+' '+ci(lambda x:rate[k](x,p)-rate[k](x,b)) for k in('go','pha','inv','tl','don')),'| cơ chế hơn/kém',sum(rate['go']([s],p)>rate['go']([s],b)+1e-9 for s in S),sum(rate['go']([s],p)<rate['go']([s],b)-1e-9 for s in S))
    print('Δ tiên tri τ − sớm nhất',ci(lambda x:rate['go'](x,'τ tiên tri (f5c)')-rate['go'](x,'τ sớm nhất (f5c)')))
    print('Theo loại luật (gỡ %: trội / f5c / cùng cổng một nghiệm)');L=collections.defaultdict(list)
    for s in S:
        for n in M.rules(s)[1]:L[n].append(s)
    for n in sorted(L):print('  ',n,len(L[n]),'cơ chế',' / '.join(f"{rate['go'](L[n],m):.0f}" for m in(p,'τ sớm nhất (f5c)','một nghiệm cùng cổng')))
if __name__=='__main__':
    a={(d['seed'],d['v']):d for f in sorted(glob.glob(sys.argv[1]+'*.pkl')) for d in A.load(f)};R=[]
    for f in sorted(glob.glob(sys.argv[2]+'*.pkl')):
        for d in A.load(f):R.append(case(a[d['seed'],d['v']],d,random.Random(d['seed']*100+d['v'])))
    if len(sys.argv)>3:open(sys.argv[3],'w').write('\n'.join(json.dumps(r) for r in R))
    bang(R)
