"""F3: chỉ dùng mô hình ở đơn vị PHÂN KỲ. Đơn vị có mọi trường với tới được giống hệt trong nhật ký thật -> chép ghi đã quan sát (tất định + cục bộ).
Đơn vị phân kỳ -> F2; bên ghi mà F2 cũng không giải thích được -> chưa giải (từ chối). Tuỳ chọn 'mien': đơn vị phân kỳ nằm ngoài miền đã thấy -> từ chối."""
exec(F2SRC)
class Unres(Exception):pass
def learn3(G,ns,logs,cap):
    """như learn2 nhưng bác theo TỪNG bên ghi"""
    rf=set()
    while 1:
        L=[(s0,[e if e['writer'] not in rf else dict(e,writer='user',goc=e['writer']) for e in E]) for s0,E in logs]
        try:box,X,b=learn2(G,ns,L,cap)
        except Over:return None,{},{'*'}
        if not b:return box,X or {},rf
        # tìm bên ghi gây bác: thử riêng từng bên
        W={e['writer'] for _,E in L for e in E}-{'user','agent'};new=set()
        for w in W:
            M=[(s0,[e if e['writer'] in('user','agent',w) else dict(e,writer='user') for e in E]) for s0,E in L]
            try:
                if learn2(G,ns,M,cap)[2]:new.add(w)
            except Over:new.add(w)
        if not new:return None,{},{'*'}
        rf|=new
base=lambda A,S:json.dumps([{a:v for a,v in A.items() if not a.startswith('P.')},S],sort_keys=True)
def obs(s0,E,tab):
    s=copy.deepcopy(s0);O={}
    for e in E:
        if e['writer'] not in('user','agent'):
            for k,A,S,w in units(s,e,e['writes'],tab.get(e['writer'])):O[e['id'],k]=(base(A,S),w)
        put(s,e['writes'])
    return O
def dom(G,ns,logs,box,Z,tab,cap,rf):
    H={}
    for a,L in logs:
        s=copy.deepcopy(a)
        for e in L:
            w=e['writer']
            if w not in('user','agent') and w not in rf:
                W=outs(G,ns,e,s,box,1)[0][1]
                for k,A,S,q in units(s,e,W,tab.get(w)):
                    h=H.setdefault((w,shp(e,k,q)),{})
                    for f,v in feats(A).items():h[f]=(min(h[f][0],v),max(h[f][1],v)) if f in h else (v,v)
            put(s,e['writes'])
    return H
def query3(G,ns,s0,E,skip,box,Z,tab,rf,O,H,cap,width,st):
    F=[(copy.deepcopy(s0),box,Z.get('X',{}))]
    for e in E:
        if e['id'] in skip:continue
        w=e['writer'];N={}
        for s,b,x in F:
            if w in('user','agent'):i=e['input'];R=[([[i['table'],i['id'],i['field'],i['value']]],b,x)]
            else:
                U0=units(s,e,[],tab.get(w));cp={k:O[e['id'],k][1] for k,A,S,_ in U0 if O.get((e['id'],k),(0,))[0]==base(A,S)};div=[u[0] for u in U0 if u[0] not in cp];st['dv']+=len(U0);st['pk']+=len(div)
                if not div:R=[([q for k in cp for q in cp[k]],b,x)]
                elif w in rf or '*' in rf:raise Unres
                else:
                    R=[];seen={}
                    for _,W,bb in outs(G,ns,e,s,b,cap):
                        if W is None:raise Over
                        US=units(s,e,W,tab.get(w));Wd=[q for u in US if u[0] not in cp for q in u[3]]
                        if H is not None:
                            for k,A,S,q in US:
                                if k in cp:continue
                                h=H.get((w,shp(e,k,q)),{})
                                if any(f not in h or not h[f][0]<=v<=h[f][1] for f,v in feats(A).items()):raise Unres
                        seen.setdefault(json.dumps(Wd),[Wd,[]])[1].append(bb)
                    fix=[q for k in cp for q in cp[k]]
                    for W,bs in seen.values():
                        if w in x:
                            for o,g,c in apply_div(e,s,W,x[w],tab.get(w),cap,cp):R.append((fix+o,hull(bs),{**x,w:dict(g=g,c=c,sh=x[w]['sh'])}))
                        else:R.append((fix+W,hull(bs),x))
            for W,bb,xx in R:
                t={a:{i:dict(r) for i,r in y.items()} for a,y in s.items()};put(t,W);kk=json.dumps(t,sort_keys=True)
                if kk in N:
                    o=N[kk];m={}
                    for q in xx:
                        L=[o[2][q],xx[q]];m[q]=dict(sh=xx[q]['sh'],g={f:(min(l['g'][f][0] for l in L if f in l['g']),max(l['g'][f][1] for l in L if f in l['g'])) for f in set(L[0]['g'])|set(L[1]['g'])},c={p:L[0]['c'][p]|L[1]['c'][p] for p in L[0]['c']})
                    N[kk]=(t,hull([o[1],bb]),m)
                else:N[kk]=(t,bb,xx)
        if len(N)>width:raise Over
        F=list(N.values())
    return [f[0] for f in F]
_units=units
def apply_div(e,s,W,x,tab,cap,cp):
    global units
    units=lambda *a:[u for u in _units(*a) if u[0] not in cp]
    try:return apply(e,s,W,x,tab,cap)
    finally:units=_units
def main3():
    import time
    tab={'repricer':['item'],'reorder':['item']}
    for j in json.load(sys.stdin):
        r={};T=C_(j['rt']);t0=time.time();G,ns=build(j['code']);logs=j['hist']+[[j['s0'],j['E']]];box,Z,rf=learn3(G,ns,logs,3000);r['bac']=sorted(rf);O=obs(j['s0'],j['E'],tab);sk=set(j['skip'])
        if box is None:box={}
        L=[(a,[e if e['writer'] not in rf else dict(e,writer='user') for e in E]) for a,E in logs]
        PB,PZ=point(box,j['ops'],'gan'),occam(Z,box,j['ops'])
        r['nc']=int('*' in rf or all(factual_w(G,ns,a,E,PB,PZ,j['cap']) for a,E in L));H=dom(G,ns,L,PB,Z,tab,j['cap'],rf) if '*' not in rf else {}
        for nm,b,z,h,wd in(('mot',PB,PZ,None,2),('tap',box,Z,None,j['width']),('mien',box,Z,H,j['width'])):
            st=dict(dv=0,pk=0)
            try:Q=query3(G,ns,j['s0'],j['E'],sk,b,z,tab,rf,O,h,j['cap'],wd,st);S={C_(q) for q in Q};r[nm]=[len(S),int(S=={T}),int(T in S)]
            except Unres:r[nm]=[-2,0,0]
            except Over:r[nm]=[-1,0,0]
            r['st']=[st['dv'],st['pk']]
        r['ms']=round(1000*(time.time()-t0));print(json.dumps(r),flush=True)
def factual_w(G,ns,s0,E,box,Z,cap):
    s=copy.deepcopy(s0);X,tab=Z.get('X',{}),Z.get('tab',{})
    for e in E:
        w=e['writer']
        if w not in('user','agent'):
            W=outs(G,ns,e,s,box,1)[0][1]
            if W is not None and w in X:W=apply(e,s,W,X[w],tab.get(w),cap)[0][0]
            if W is None or eff(W)!=eff(e['writes']):return 0
        put(s,e['writes'])
    return 1
main3()
