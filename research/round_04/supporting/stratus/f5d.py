"""F5b (mỗi ngoại lệ đi với hộp ngưỡng RIÊNG, hộp lấy đúng hậu tố ngắn hơn điểm truy vấn): tập giả thuyết ĐỒNG THỜI (ngưỡng tự do) x (không hoặc một ngoại lệ 'd*phi >= c thì ghi theo mẫu A' cho mỗi bên ghi), không dùng Occam.
Bổ đề hậu tố: với (phi,d) cố định, ngoại lệ phủ hậu tố U_c={d*phi>=c}. (i) nội dung khả thi co lại khi c giảm; (ii) hộp ngưỡng nới ra khi c giảm.
=> chỉ cần c_thấp (hậu tố dài nhất còn nội dung khả thi) và c_cao (hậu tố ngắn nhất mà phần còn lại vẫn có ngưỡng khớp).
Tại đơn vị truy vấn: gom mọi giá trị có thể có; ô nào không duy nhất -> TOP. Mỗi đơn vị xét độc lập nên là bao ngoài."""
exec(F4SRC)
def reach(s,seeds):
    """toàn bộ dòng với tới được, mọi trường, kể cả chuỗi và sự vắng mặt"""
    seen=set();out={};Q=[(k,0) for k in seeds]
    while Q:
        k,d=Q.pop(0)
        if k in seen:continue
        seen.add(k);out[k]={t:s[t][k] for t in s if k in s[t]}
        if d<2:Q+=[(v,d+1) for r in out[k].values() for v in r.values() if isinstance(v,str)]
    return out
def sk(e,k):return ([k] if k else [])+[v for v in e['input'].values() if isinstance(v,str)]
def rb(s,e,k):return json.dumps([e['input'],k,reach(s,sk(e,k))],sort_keys=True)
def W5(G,ns,w,logs,PB,tab,cap):
    """bảng đơn vị của một bên ghi trong mọi nhật ký; sự kiện (e,s,ghi thật theo đơn vị)"""
    EV=[];T=[]
    for s0,E in logs:
        s=copy.deepcopy(s0)
        for e in E:
            if e['writer']==w:
                W=outs(G,ns,e,s,PB,1)[0][1];U=units(s,e,W or [],tab);TU=units(s,e,e['writes'],tab);ids=[]
                for u,t in zip(U,TU):ids.append(len(T));T.append(dict(F=feats(u[1]),A=u[1],S=u[2],t={pat(q,e,u[0]):q[3] for q in t[3]}))
                EV.append((e,copy.deepcopy(s),ids,[eff(t[3]) for t in TU]))
            put(s,e['writes'])
    return EV,T
def fit(G,ns,EV,drop,tab,cap,memo):
    kk=frozenset(drop)
    if kk in memo:return memo[kk]
    box={}
    for e,s,ids,tr in EV:
        if all(i in drop for i in ids):continue
        good=[]
        for _,W,b in outs(G,ns,e,s,box,cap):
            if W is None:continue
            U=units(s,e,W,tab)
            if all(i in drop or eff(u[3])==t for i,u,t in zip(ids,U,tr)):good.append(b)
        if not good:memo[kk]=None;return None
        box=hull(good)
    memo[kk]=box;return box
def cont(T,ids):
    c=None
    for i in ids:
        u=T[i];d={p:forms(v,u['A'],u['S']) for p,v in u['t'].items()}
        if c is None:c=d
        elif set(c)!=set(d):return None
        else:c={p:c[p]&d[p] for p in c}
        if any(not v for v in c.values()):return None
    return c
def learn5(G,ns,w,logs,PB,tab,cap):
    EV,T=W5(G,ns,w,logs,PB,tab,cap);memo={};b0=fit(G,ns,EV,(),tab,cap,memo);X=[];BX=[b0] if b0 is not None else [];n=len(T)
    ph=sorted({f for u in T for f in u['F']})
    for f in ph:
        for d in(1,-1):
            V={};non=[]
            for i,u in enumerate(T):
                if f in u['F']:V.setdefault(d*u['F'][f],[]).append(i)
            lv=sorted(V,reverse=True);c=None;pre=[];j=0
            # đi từ hậu tố ngắn: C[j]= nội dung khả thi khi phủ j mức cao nhất
            C=[None];ids=[]
            for v in lv:
                x=cont(T,V[v]) 
                if x is None:break
                if j:
                    if set(x)!=set(c):break
                    x={p:x[p]&c[p] for p in x}
                    if any(not q for q in x.values()):break
                c=x;ids+=V[v];C.append(c);j+=1
            m=len(C)-1;D=lambda j,lv=lv,V=V:frozenset(i for v in lv[:j] for i in V[v])
            bm=fit(G,ns,EV,D(m),tab,cap,memo) if m else b0
            if bm is None:continue            # phủ tối đa vẫn không cứu được -> loại (phi,d)
            lo=0
            if b0 is None:
                a,z=1,m
                while a<z:
                    q=(a+z)//2
                    if fit(G,ns,EV,D(q),tab,cap,memo) is None:a=q+1
                    else:z=q
                lo=a
            BX.append(bm);X.append((f,d,lv,C,lo,m,D))
    return dict(ok=bool(BX),box=hull(BX) if BX else {},PB=PB,X=X,b0=b0 is not None,n=n,B0=b0,fit=lambda D:fit(G,ns,EV,D,tab,cap,memo))
LOG=[]
def options(M,e,k,u,W,allow,nom):
    """mọi bộ ghi có thể của một đơn vị ở nhánh kết quả u của P. allow(box)=tập nhánh của đơn vị này dưới box"""
    A,S=nom[1],nom[2];F=feats(A);R=[];me=str(sorted(eff(W).items()));plain=M['b0'] and me in allow(M['B0']);fire={};seen=set()
    for f,d,lv,C,lo,m,D in M['X']:
        if f not in F:
            bx=M['fit'](D(m))
            if not plain and bx is not None and me in allow(bx):plain=True
            continue
        x=d*F[f];gt=sum(v>x for v in lv);j=sum(v>=x for v in lv);q=max(j,lo)
        if not plain:
            z=min(gt,m)
            if z>=lo and z not in(0,) and D(z) not in seen:
                seen.add(D(z));bx=M['fit'](D(z))
                if bx is not None and me in allow(bx):plain=True
        if q<=m:
            if q==0:M['_free']=(f,d);return None
            fire[f,d]=C[q]
    if plain:R.append({p:{json.dumps(v)} for p,v in {pat(q,e,k):q[3] for q in W}.items()})
    M['_fire']=[(f,d,sum(1 for i in D(max(sum(v>=d*F[f] for v in lv),lo))) if f in F else 0) for f,d,lv,C,lo,m,D in M['X'] if (f,d) in fire];M['_np']=len(R)
    for c in fire.values():R.append({p:{json.dumps(ev(z,A,S)) for z in V} for p,V in c.items()})
    return R
def query5(G,ns,s0,E,skip,M,tab,O,foot,cap,mode):
    s=copy.deepcopy(s0);pre=copy.deepcopy(s0);st=collections.Counter()
    for e in E:
        w=e['writer']
        if e['id'] not in skip:
            if w in('user','agent'):i=e['input'];put(s,[[i['table'],i['id'],i['field'],i['value']]])
            else:
                fix=[];top=set();div=[]
                for k,A,S,_ in units(s,e,[],tab.get(w)):
                    r=rb(s,e,k)
                    if json.dumps(TOP) in r or any(v==TOP for x in reach(s,sk(e,k)).values() for y in x.values() for v in y.values()):LOG.append([e['id'],k,w,'lan',None]);top|={(p,k) for p in foot[w]}
                    elif O.get((e['id'],k),(0,))[0]==r:fix+=O[e['id'],k][1];st['chep']+=1
                    elif mode=='khong' or not M[w]['ok']:LOG.append([e['id'],k,w,'bac',None]);top|={(p,k) for p in foot[w]};st['top']+=1
                    else:div.append(k)
                new=[]
                if div:
                    ss={t:{i:{f:(pre.get(t,{}).get(i,{}).get(f) if v==TOP else v) for f,v in r.items()} for i,r in q.items()} for t,q in s.items()}
                    PO={k:{} for k in div};lost=0
                    for _,W,_b in outs(G,ns,e,ss,M[w]['box'],cap):
                        if W is None:lost=1;continue
                        for u in units(ss,e,W,tab.get(w)):
                            if u[0] in PO:PO[u[0]][json.dumps(eff(u[3]).__repr__())]=u
                    AM={}
                    def mk(k):
                        def allow(bx):
                            kk=str(sorted(bx.items(),key=str))
                            if kk not in AM:
                                AM[kk]={}
                                for _,W,_b in outs(G,ns,e,ss,bx,cap):
                                    for u in units(ss,e,W or [],tab.get(w)):AM[kk].setdefault(u[0],set()).add(str(sorted(eff(u[3]).items())))
                            return AM[kk].get(k,())
                        return allow
                    NO={u[0]:u for u in units(ss,e,outs(G,ns,e,ss,M[w]['PB'],1)[0][1] or [],tab.get(w))}
                    for k in div:
                        R=[];free=lost;fi=[];npl=0
                        for u in PO[k].values():
                            o=options(M[w],e,k,u,u[3],mk(k),NO[k])
                            if o is None:free=1;break
                            fi+=M[w]['_fire'];npl+=M[w]['_np']
                            R+=o
                        if free or not R:LOG.append([e['id'],k,w,'tran' if lost else 'chuathay' if free else 'rong',M[w].get('_free')]);top|={(p,k) for p in foot[w]}|{(pat(q,e,k),k) for u in PO[k].values() for q in u[3]};st['tudo']+=1;continue
                        _n=len(top)
                        for p in set().union(*R):
                            v=set().union(*[r.get(p,{None}) for r in R])
                            if len(v)==1 and None not in v and 'null' not in v:new.append(unpat(p,e,k)+[json.loads(min(v))])
                            else:top.add((p,k))
                        if len(top)>_n:
                            pl=R[:0];one=lambda L:len({json.dumps([[str(p),sorted(v)] for p,v in sorted(r.items(),key=str)]) for r in L})
                            LOG.append([e['id'],k,w,'nguong' if npl>1 and not fi else 'ngoaile' if npl<=1 else 'ca hai',[npl,sorted(x[2] for x in fi)[:1],len(fi),len(U0) if 0 else M[w]['n'],int(M[w]['b0'])]])
                        st['mh']+=1
                put(s,fix+new+[unpat(p,e,k)+[TOP] for p,k in top])
        put(pre,e['writes'])
    return s,st
def prep(j):
    tab={'repricer':['item'],'reorder':['item']};G,ns=build(j['code']);logs=j['hist']+[[j['s0'],j['E']]];foot={};O={}
    for s0,E in logs:
        s=copy.deepcopy(s0)
        for e in E:
            if e['writer'] not in('user','agent'):
                foot.setdefault(e['writer'],set())
                for k,A,S,q in units(s,e,e['writes'],tab.get(e['writer'])):
                    foot[e['writer']].update(pat(z,e,k) for z in q)
                    if E is j['E']:O[e['id'],k]=(rb(s,e,k),q)
            put(s,e['writes'])
    return tab,G,ns,logs,foot,O
def main5():
    import time
    fl=lambda s:{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()}
    for j in json.load(sys.stdin):
        t0=time.time();tab,G,ns,logs,foot,O=prep(j);PB=point({},j['ops'],'gan');M={}
        for w in foot:
            try:M[w]=learn5(G,ns,w,logs,PB,tab.get(w),3000)
            except Over:M[w]=dict(ok=False,box={},X=[],b0=False,n=-1)
        r=dict(bac=[w for w in M if not M[w]['ok']],nx={w:[M[w]['n'],len(M[w]['X']),int(M[w]['b0'])] for w in M});cur=fl(j['cur']);T=fl(j['rt']);need={k for k in set(cur)|set(T) if not same(cur.get(k,'∅'),T.get(k,'∅'))}
        for m in('khong','rong'):
            try:q,st=query5(G,ns,j['s0'],j['E'],set(j['skip']),M,tab,O,foot,j['cap'],m)
            except Over:r[m]=None;continue
            C=fl(q);K=set(C)|set(cur)|set(T);ce={k:C.get(k,'∅') for k in K if C.get(k,'∅')!=TOP}
            r[m]=dict(K=len(K),cert=len(ce),sai=sum(not same(v,T.get(k,'∅')) for k,v in ce.items()),can=len(need),cancert=sum(k in ce and same(ce[k],T.get(k,'∅')) for k in need),het=int(len(ce)==len(K)),sua=sum(not same(v,cur.get(k,'∅')) for k,v in ce.items()),suasai=sum(not same(v,cur.get(k,'∅')) and not same(v,T.get(k,'∅')) for k,v in ce.items()),st=dict(st),ds=[[list(k),cur.get(k,'∅'),v,T.get(k,'∅')] for k,v in ce.items() if not same(v,T.get(k,'∅'))])
        r['ms']=round(1000*(time.time()-t0));print(json.dumps(r),flush=True)
main5()
