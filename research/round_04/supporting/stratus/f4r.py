"""F4: chứng nhận theo ô. Đơn vị không phân kỳ: chép quan sát. Phân kỳ và giải được: chạy theo tập. Còn lại: mọi ô trong dấu chân của đơn vị thành TOP và lan tiếp.
Chế độ: khong (không mô hình), tap (F2 trên phân kỳ), mien (F2, chỉ trong miền đã thấy), mot (một nghiệm, không TOP trừ bên ghi bị bác)."""
exec(F3SRC)
TOP='\\u22a4'
import random
GATE=(None,0)
def dom2(G,ns,logs,box,tab,rf):
    H={};V={}
    for a,L in logs:
        s=copy.deepcopy(a)
        for e in L:
            w=e['writer']
            if w not in('user','agent') and w not in rf:
                for k,A,S,q in units(s,e,outs(G,ns,e,s,box,1)[0][1] or [],tab.get(w)):
                    H.setdefault((w,shp(e,k,q)),[]).append(feats(A))
                    for f,v in A.items():V.setdefault((w,f),[]).append(v)
            put(s,e['writes'])
    return H,{k:max(max(v)-min(v),1) for k,v in V.items()}
def query4(G,ns,s0,E,skip,box,Z,tab,rf,O,H,foot,cap,width,mode):
    F=[(copy.deepcopy(s0),box,Z.get('X',{}))];fs=copy.deepcopy(s0);nt=0
    for e in E:
        w=e['writer'];pre=fs
        if e['id'] not in skip:
            N={}
            for s,b,x in F:
                if w in('user','agent'):i=e['input'];R=[([[i['table'],i['id'],i['field'],i['value']]],b,x)]
                else:
                    U0=units(s,e,[],tab.get(w));cp={k:O[e['id'],k][1] for k,A,S,_ in U0 if O.get((e['id'],k),(0,))[0]==base(A,S)};fix=[q for k in cp for q in cp[k]];bad=set()
                    for k,A,S,_ in U0:
                        if k in cp:continue
                        seeds=[k] if k else [v for v in e['input'].values() if isinstance(v,str)]
                        if mode=='khong' or w in rf or '*' in rf or any(v==TOP for r in rows(s,seeds).values() for v in r.values()):bad.add(k)
                    div=[u[0] for u in U0 if u[0] not in cp and u[0] not in bad]
                    tops=lambda B:[unpat(p,e,k)+[TOP] for k in B for p in foot[w]]
                    if not div:R=[(fix+tops(bad),b,x)]
                    else:
                        ss={t:{i:{f:(pre.get(t,{}).get(i,{}).get(f) if v==TOP else v) for f,v in r.items()} for i,r in q.items()} for t,q in s.items()} if any(v==TOP for q in s.values() for r in q.values() for v in r.values()) else s
                        seen={};R=[]
                        for _,W,bb in outs(G,ns,e,ss,b,cap):
                            if W is None:raise Over
                            US=units(ss,e,W,tab.get(w));B2=set(bad)
                            if GATE[0]:
                                g0,thr=GATE;alt={}
                                if g0=='bien':
                                    wb={q:((lo+hi)/2-thr,(lo+hi)/2+thr) for q,(lo,hi) in box.items()}
                                    for _,WW,_b in outs(G,ns,e,ss,wb,cap):
                                        for u in units(ss,e,WW or [],tab.get(w)):alt.setdefault(u[0],set()).add(str(sorted(eff(u[3]).items())))
                                for k,A,S,q in US:
                                    if k not in div:continue
                                    h=HL.get((w,shp(e,k,q)),[])
                                    if g0=='mien':no=any(not h or any(f not in z for z in h[:1]) or not min(z.get(f,INF) for z in h)<=v<=max(z.get(f,-INF) for z in h) for f,v in feats(A).items())
                                    elif g0=='gan':
                                        B0=[f for f in A if not f.startswith('P.')];no=not h or min(max([abs(A[f]-z.get(f,INF))/SC.get((w,f),1) for f in B0] or [0]) for z in h)>thr
                                    elif g0=='nhanh':no=len(h)<thr
                                    elif g0=='bien':no=len(alt.get(k,()))!=1
                                    elif g0=='ngau':no=random.Random(f"{e['id']}|{k}|{e['input']}|{len(E)}|{s0['item']['I0']}").random()<thr
                                    if no:B2.add(k)
                            Wd=[q for u in US if u[0] in div and u[0] not in B2 for q in u[3]];kk=json.dumps([Wd,sorted(map(str,B2))]);seen.setdefault(kk,[Wd,B2,[]])[2].append(bb)
                        for W,B2,bs in seen.values():
                            g=fix+tops(B2)
                            if w in x:
                                for o,gg,c in apply_div(e,ss,W,x[w],tab.get(w),cap,set(cp)|B2):R.append((g+o,hull(bs),{**x,w:dict(g=gg,c=c,sh=x[w]['sh'])}))
                            else:R.append((g+W,hull(bs),x))
                for W,bb,xx in R:
                    t={a:{i:dict(r) for i,r in y.items()} for a,y in s.items()};put(t,W);kk=json.dumps(t,sort_keys=True)
                    if kk in N:
                        o=N[kk];m={}
                        for q in xx:
                            L=[o[2][q],xx[q]];m[q]=dict(sh=xx[q]['sh'],g={f:(min(l['g'][f][0] for l in L if f in l['g']),max(l['g'][f][1] for l in L if f in l['g'])) for f in set(L[0]['g'])|set(L[1]['g'])},c={p:L[0]['c'][p]|L[1]['c'][p] for p in L[0]['c']})
                        N[kk]=(t,hull([o[1],bb]),m)
                    else:N[kk]=(t,bb,xx)
            F=list(N.values())
            if len(F)>width:   # vượt trần: gộp thành một trạng thái, ô khác nhau thành TOP (nới lỏng, vẫn bao ngoài)
                Q=[f[0] for f in F];t={}
                for a in set().union(*Q):
                    for i in set().union(*[q.get(a,{}) for q in Q]):
                        for f in set().union(*[q.get(a,{}).get(i,{}) for q in Q]):
                            v=[q.get(a,{}).get(i,{}).get(f,'∅') for q in Q];t.setdefault(a,{}).setdefault(i,{})[f]=v[0] if all(same(y,v[0]) for y in v) else TOP
                F=[(t,box,Z.get('X',{}))]
        fs=copy.deepcopy(fs);put(fs,e['writes'])
    return [f[0] for f in F]
def main4():
    import time
    tab={'repricer':['item'],'reorder':['item']};fl=lambda s:{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()}
    for j in json.load(sys.stdin):
        r={};t0=time.time();G,ns=build(j['code']);logs=j['hist']+[[j['s0'],j['E']]];box,Z,rf=learn3(G,ns,logs,3000);r['bac']=sorted(rf);O=obs(j['s0'],j['E'],tab);sk=set(j['skip']);box=box or {}
        foot={}
        for s0,E in logs:
            for e in E:
                if e['writer'] not in('user','agent'):
                    for k,A,S,q in units(s0,e,e['writes'],tab.get(e['writer'])):foot.setdefault(e['writer'],set()).update(pat(z,e,k) for z in q)
                    foot.setdefault(e['writer'],set())
        L=[(a,[e if e['writer'] not in rf else dict(e,writer='user') for e in E]) for a,E in logs];PB,PZ=point(box,j['ops'],'gan'),occam(Z,box,j['ops']);H=dom(G,ns,L,PB,Z,tab,j['cap'],rf) if '*' not in rf else {}
        cur=fl(j['cur']);T=fl(j['rt']);need={k for k in set(cur)|set(T) if not same(cur.get(k,'∅'),T.get(k,'∅'))}
        global GATE,HL,SC
        HL,SC=dom2(G,ns,L,PB,tab,rf) if '*' not in rf else ({},{})
        SW=[('khong',None,0)]
        for m in('mot','tap'):
            SW+=[(m,None,0),(m,'mien',0)]+[(m,'gan',t) for t in(.02,.05,.1,.15,.2,.3,.5)]+[(m,'nhanh',t) for t in(2,5,10,20,40,80,160)]
        SW+=[('mot','bien',t) for t in(.5,1,2,5,10,20,50,100)]+[('mot','ngau',t) for t in(.05,.1,.2,.3,.5,.7)]
        for m,g,t in SW:
            GATE=(g,t);t1=time.time()
            try:Q=query4(G,ns,j['s0'],j['E'],sk,PB if m=='mot' else box,PZ if m=='mot' else Z,tab,rf,O,H,foot,j['cap'],2 if m=='mot' else j['width'],m)
            except Over:r[f'{m}|{g}|{t}']=None;continue
            C=[fl(q) for q in Q];K=set().union(*C)|set(cur);ce={k:C[0].get(k,'∅') for k in K if all(same(c.get(k,'∅'),C[0].get(k,'∅')) for c in C) and C[0].get(k,'∅')!=TOP}
            r[f'{m}|{g}|{t}']=[len(need),sum(k in ce and same(ce[k],T.get(k,'∅')) for k in need),sum(not same(v,cur.get(k,'∅')) for k,v in ce.items()),sum(not same(v,cur.get(k,'∅')) and not same(v,T.get(k,'∅')) for k,v in ce.items()),round(1000*(time.time()-t1),1)]
        r['ms']=round(1000*(time.time()-t0));print(json.dumps(r),flush=True)
main4()
