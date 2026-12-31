"""Đối chứng tầm thường cho đối thủ có đích (Codex 101), tập phát triển, không gọi model.
1) hoán vị điểm nghi trong cơ chế  2) tín hiệu có sẵn trong danh sách  3) danh sách của TGT0 có chứa lần gọi sai không  4) xếp câu hỏi theo hậu quả cuối V(i)"""
import sys,os,json,random,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import it_ct as I,cham as C,doi,chamdoi as K,quyetdinh as QD,that,hoi
from hoi_v1 import same
from concurrent.futures import ProcessPoolExecutor
fl,H,J,g=C.fl,C.H,C.J,K.g;V=('IND','DIV','TGTA') if I.XN else ('IND','DIV','TGT','TGT0','TGTQ','TGTA');NP=200
def one(q):
    cd,s=q;w=J(I.ca(s,cd));cur,rt=fl(w['st']),fl(J(w['rt']));h=doi.h0(s,cd);z=K.Z[cd,s];r0=fl(doi.Z0[s,cd,0]['r']);ev={e['id']:e for e in w['E']};T=that.code(s)
    co=lambda n:[p['code'] for p in z[n]['ps'] if p['khop'] and 'code' in p]
    P={n:co(n) for n in V if n in z};P['IND']=[C.M.Y.code(doi.Z0[s,cd,k]) for k in(1,2) if doi.Z0[s,cd,k]['khop']]+(co('IND3') if I.XN else [doi.PY.findall(z['IND3']['turns'][-1])[-1]] if z['IND3']['ps'][0]['khop'] else [])
    A,B=QD.vet(h,w);ct=QD.muc(h,w);W0={a['id']:a['W'] for a in A};ids=[b['id'] for b in B if ct[b['id']]<1e9]
    calls=[(b['w'],b['s'],dict(id=b['id'],writer=b['w'],input=ev[b['id']]['input'])) for b in B];base=[sorted(map(json.dumps,b['W'])) for b in B];rg=random.Random(s)
    lech={b['id'] for i,b in enumerate(B) if same([T],calls)[0][i]!=base[i]} if 0 else (lambda x:{b['id'] for i,b in enumerate(B) if x[i]!=base[i]})(same([T],calls)[0])
    ds=[q['id'] for q in doi.chungthuc(h,w)[:14]]
    doiw={b['id']:sum(json.dumps(x) not in set(map(json.dumps,W0[b['id']])) for x in b['W'])+sum(json.dumps(x) not in set(map(json.dumps,b['W'])) for x in W0[b['id']]) for b in B}
    D={};VV={}
    for n,cs in P.items():
        R=same(cs,calls) if cs else [];D[n]={b['id']:sum(r[i]!=base[i] for r in R)/max(1,len(R)) for i,b in enumerate(B)}
        v=collections.Counter()
        for c in cs:
            Rh=fl(hoi.mophong(c,c,w,[[]])[0]);d0=H(r0,Rh)
            for i,x in zip(ids,hoi.mophong(h,c,w,[[i] for i in ids])):v[i]+=(d0-H(fl(x),Rh))/len(cs)
        VV[n]=v
    HV=[rg.sample(ids,len(ids)) for _ in range(20)];F={'số ghi đổi':lambda i:doiw[i],'có ghi đổi':lambda i:doiw[i]>0}
    for n in P:F[n]=lambda i,n=n:D[n][i];F[n+' V']=lambda i,n=n:VV[n][i]
    Q=[]
    for f in F.values():
        for t in range(20):o=list(HV[t]);o.sort(key=f,reverse=True);Q+=[o[:b] for b in(1,2,3)]
    for n in P:        # hoán vị điểm giữa các lần gọi
        for t in range(20):v=[D[n][i] for i in ids];rg.shuffle(v);m=dict(zip(ids,v));o=list(HV[t]);o.sort(key=m.get,reverse=True);Q+=[o[:b] for b in(1,2,3)]
    r=[H(fl(x),rt) for x in hoi.mophong(h,T,w,Q)];N=list(F)+[n+' hoán vị' for n in P];O={n:sum(r[60*a:60*a+60])/60 for a,n in enumerate(N)}
    # ô: điểm nghi, và tín hiệu có sẵn
    cell=[];by=collections.Counter()
    for b in B:
        for x in b['W']+W0[b['id']]:by[tuple(x[:3])]=max(by[tuple(x[:3])],doiw[b['id']])
    RR={n:[fl(p['r']) for p in z[{'IND':'IND3'}.get(n,n)]['ps'] if p['khop']]+([fl(doi.Z0[s,cd,k]['r']) for k in(1,2) if doi.Z0[s,cd,k]['khop']] if n=='IND' else []) for n in P}
    for k in sorted(set(cur)|set(r0)):
        if g(r0,k)!=g(cur,k):cell.append((k[0]+'.'+str(k[-1]),g(r0,k)!=g(rt,k),{**{n:sum(g(x,k)!=g(r0,k) for x in R)/(1+len(R)) for n,R in RR.items()},'số ghi đổi':by[k]}))
    return cd,s,H(cur,rt),O,cell,len(lech),len(lech&set(ds)),len(ids),len(ds)
def rr(L,cov=.75):
    G=collections.defaultdict(list)
    for e,d in L:G[d].append(e)
    m=tot=cov*len(L);x=0
    for u in sorted(G):
        y=min(len(G[u]),m);x+=y*sum(G[u])/len(G[u]);m-=y
        if m<=0:break
    return 100*x/tot
if __name__=='__main__':
    with ProcessPoolExecutor(9) as ex:R=list(ex.map(one,[(cd,s) for cd in reversed(K.CDS) for s in K.DU]))
    for cd in reversed(K.CDS):
        q=[r for r in R if r[0]==cd];print('\n##',cd,'| lần gọi h0 sai',sum(r[5] for r in q),'có trong danh sách TGT0',sum(r[6] for r in q),'| lần gọi đổi đầu vào',sum(r[7] for r in q),'dài danh sách',sum(r[8] for r in q))
        can=sum(r[2] for r in q);print('gỡ % khi hỏi 1-3 lần:');
        for n in q[0][3]:print(f'   {n:18s}',round(100*(1-sum(r[3][n] for r in q)/can),1))
        rg=random.Random(7);print('phát hiện, trên',sum(len(r[4]) for r in q),'ô h0 sửa: ô bị nghi, đúng là sai | rủi ro 75% | cùng điểm nhưng hoán vị trong cơ chế: TB, tỉ lệ hoán vị tốt bằng hoặc hơn')
        for n in q[0][4][0][2]:
            L=[(e,d[n]) for r in q for _,e,d in r[4]];x=rr(L);ps=[];ngh=[]
            for _ in range(1000):
                M=[]
                for r in q:v=[d[n] for _,_,d in r[4]];rg.shuffle(v);M+=[(e,a) for (_,e,_),a in zip(r[4],v)]
                ps.append(rr(M));ngh.append(sum(e for e,a in M if a>0))
            print(f'   {n:12s}',sum(d>0 for _,d in L),sum(e for e,d in L if d>0),'|',round(x,1),'|',round(sum(ps)/1000,1),sum(p<=x+1e-9 for p in ps)/1000,'| ô sai trúng khi hoán vị TB',round(sum(ngh)/1000,1))
