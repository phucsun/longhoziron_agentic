"""Phân xử A/B/C bằng quy hoạch động chính xác trên miền hữu hạn. python3 arch/abc.py N_MOI_TRUONG N_TIEN_TRINH
Đơn vị i có loại z_i. Bên khác ghi y_i=f(x_i,z_i), f chưa biết. Agent đổi x: 0->1. Lỗi (xác suất p) => đích là f(0,z_i) cho mọi i.
Lịch sử đã thấy f(0,z) với z thuộc seen. Trước khi làm: hỏi f(0,z) giá cp; chừa đơn vị lại một nhịp giá e mỗi đơn vị (nó không bị hại VÀ cho thấy f(0,z)).
Sau lỗi: hỏi f(0,z) giá cs nếu z tái tạo được (rho). Đơn vị bất khả đảo (irr) đã bị ghi sai thì mất lam dù biết gì. Mỗi ô sai mất lam.
Chi phí = kỳ vọng mọi khoản, kể cả trước lỗi. Mọi kiến trúc dùng cùng prior, cùng luật khôi phục Bayes."""
import sys,random,itertools,functools,collections,json,os
from concurrent.futures import ProcessPoolExecutor
TOANBO=0;V=3;Z=3;n=3
ARB=[t for t in itertools.product(range(V),repeat=2*Z)]                      # f[x*Z+z] tuỳ ý
STR=[tuple([g[z] for z in range(Z)]+[(g[z]+h)%V for z in range(Z)]) for g in itertools.product(range(V),repeat=Z) for h in range(V)]   # luật dùng chung độ dời h
def split(F,k):
    d=collections.defaultdict(list)
    for f in F:d[f[k]].append(f)
    return [(len(a)/len(F),tuple(a)) for a in d.values()]
class Env:
    def __init__(s,**k):s.__dict__.update(k)
def solve(E,F,holdinfo=1):
    """trả hàm giá trị và chính sách. F: tập cơ chế theo prior đều"""
    # véc tơ: [tổng chi phí, chi phí trước lỗi, số quan sát thêm, ô sai, ô đúng bị phá, khôi phục trọn, trạng thái không khớp f nào]; tuyến tính theo xác suất
    add=lambda *L:tuple(map(sum,zip(*L)));mul=lambda w,a:tuple(w*x for x in a)
    @functools.lru_cache(None)
    def fin(F,S):       # khôi phục xong các đơn vị trong S (đã bị ghi với x=1)
        x={i:collections.Counter(f[E.z[i]] for f in F).most_common(1)[0][0] for i in S};N_=len(F);w=c=ok=0
        for f in F:
            b=0
            for i in S:
                if i in E.irr:b+=f[E.z[i]]!=f[Z+E.z[i]]
                else:e_=f[E.z[i]]!=x[i];b+=e_;c+=e_ and f[E.z[i]]==f[Z+E.z[i]]
            w+=b;ok+=b==0
        R=[i for i in S if i not in E.irr];bad=not any(all(f[E.z[i]]==x[i] for i in R) for f in F)
        return(E.lam*w/N_,0,0,w/N_,c/N_,ok/N_,float(bad))
    @functools.lru_cache(None)
    def post(F,S,ok):   # sau lỗi, hỏi thích nghi
        b=fin(F,S)
        if ok:
            for q in E.rho:
                sp=split(F,q)
                if len(sp)>1:
                    v=add((E.cs,0,1,0,0,0,0),*[mul(w,post(G,S,1)) for w,G in sp])
                    if v[0]<b[0]-1e-12:b=v
        return b
    @functools.lru_cache(None)
    def act(F,H,ok):
        """ghi x=1 trừ H; thấy nhật ký. Lỗi: xác suất dq phát hiện kịp (chỉ khi đã làm ít nhất một đơn vị), không kịp thì H cũng bị ghi"""
        S=tuple(i for i in range(n) if i not in H);P=[(1.,F)];dq=E.dq if S and H else 1.*(not H);A=tuple(range(n))
        for k in [Z+E.z[i] for i in S]+([E.z[i] for i in H] if holdinfo else []):P=[(w*u,G) for w,X in P for u,G in split(X,k)]
        L=[]
        for w,G in P:
            if dq:L.append(mul(w*dq,post(G,S,ok)))
            if dq<1:
                Q=[(1.,G)]
                for i in H:Q=[(a*u,X) for a,Y in Q for u,X in split(Y,Z+E.z[i])]
                L+=[mul(w*(1-dq)*a,post(X,A,ok)) for a,X in Q]
        return add((E.e*len(H),E.e*len(H),0,0,0,0,0),mul(E.p,add(*L)))
    Hs=[H for r in range(n+(1 if TOANBO else 0)) for H in itertools.combinations(range(n),r)]
    @functools.lru_cache(None)
    def pre(F,hold,ask):
        b=min(act(F,H,1) for H in(Hs if hold else [()]))
        if ask:
            for q in range(Z):
                sp=split(F,q)
                if len(sp)>1:
                    v=add((E.cp,E.cp,1,0,0,0,0),*[mul(w,pre(G,hold,1)) for w,G in sp])
                    if v[0]<b[0]-1e-12:b=v
        return b
    s=E.__dict__;return dict(fin=fin,post=post,act=act,pre=pre)
def cond(F,E):
    """điều kiện hoá theo lịch sử: đối xứng nên lấy f(0,z)=0 cho z đã thấy"""
    return tuple(f for f in F if all(f[z]==0 for z in E.seen))
def rnd(r):
    lu=lambda a,b:a*(b/a)**r.random()
    return Env(p=lu(.01,.5),cp=lu(.02,1),cs=lu(.02,1),e=lu(.005,.5),lam=lu(.5,20),z=tuple(r.randrange(Z) for _ in range(n)),rho=tuple(z for z in range(Z) if r.random()<.5),seen=tuple(z for z in range(Z) if r.random()<.5),irr=tuple(i for i in range(n) if r.random()<.2),dq=r.random(),cl=r.choice(['tuỳ ý','dùng chung']))
def vals(E):
    F=cond(ARB if E.cl=='tuỳ ý' else STR,E);S=solve(E,F);S0=solve(E,F,0);d={}
    d['A thụ động']=S['act'](F,(),0);d['B tương tác']=S['act'](F,(),1)
    d['C chỉ hỏi trước']=S['pre'](F,0,1);d['C chỉ chừa lại']=S['pre'](F,1,0);d['C chừa lại, giấu thông tin']=S0['pre'](F,1,0);d['C tối ưu']=S['pre'](F,1,1)
    # luật đơn giản, triển khai được
    unk=[z for z in dict.fromkeys(E.z) if z not in E.seen]
    P=[(1.,F)]
    for z in unk:P=[(w*u,G) for w,X in P for u,G in split(X,z)]
    d['luôn hỏi trước hết']=tuple(map(sum,zip((E.cp*len(unk),E.cp*len(unk),len(unk),0,0,0,0),*[tuple(w*x for x in S['act'](G,(),1)) for w,G in P])))
    d['luôn chừa một']=S['act'](F,(0,),1);d['tránh bất khả đảo']=S['act'](F,tuple(E.irr)[:n-1],1)
    # luật NỢ DỄ HỎNG (đề xuất Claude): mỗi truy vấn chưa biết và không tái tạo được, so giá với p*giá trị; bất khả đảo xử như phạm vi hư hại
    def debt(E2,F2):
        T=solve(E2,F2);base=T['act'](F2,(),1)[0];ask=[]
        for q in unk:
            if q in E2.rho and E2.cs<=E2.cp:continue
            sp=split(F2,q)
            if len(sp)>1 and base-sum(w*T['act'](G,(),1)[0] for w,G in sp)>E2.cp:ask.append(q)
        H=tuple(i for i in range(n) if (E2.dq if i in E2.irr else 1)*E2.p*E2.lam*(1-1/V)*(i in E2.irr or(E2.z[i] in unk and E2.z[i] not in E2.rho and E2.z[i] not in ask))>E2.e)[:n-1];return ask,H
    def run(ask,H):
        P=[(1.,F)]
        for z in ask:P=[(w*u,G) for w,X in P for u,G in split(X,z)]
        return tuple(map(sum,zip((E.cp*len(ask),E.cp*len(ask),len(ask),0,0,0,0),*[tuple(w*x for x in S['act'](G,H,1)) for w,G in P])))
    d['C nợ dễ hỏng']=run(*debt(E,F))
    W=cond(STR if E.cl=='tuỳ ý' else ARB,E);d['C nợ dễ hỏng, sai lớp']=run(*debt(E,W))
    for nm,k in(('p x5',5),('p /5',.2)):d['C nợ dễ hỏng, '+nm]=run(*debt(Env(**{**E.__dict__,'p':min(.95,E.p*k)}),F))
    return d
def job(s):
    r=random.Random(s);E=rnd(r);return E.__dict__,vals(E)
CA=dict(goc=dict(p=.1,cp=.2,cs=.2,e=.05,lam=5,z=(0,1,2),rho=(0,1,2),seen=(),irr=(),dq=.5,cl='tuỳ ý'))
CA={'1 nhật ký đã đủ':dict(seen=(0,1,2)),'2 thiếu, hỏi được sau lỗi':{},'3 chỉ hỏi được trước':dict(rho=()),'4 bị che khuất, luật dùng chung':dict(rho=(),cl='dùng chung',seen=(0,)),'5 hai cách làm cùng kết quả (chừa lại gần miễn phí)':dict(rho=(),e=.001,cp=1),'6 thông tin đắt hơn lợi ích':dict(rho=(),cp=5,e=5),'7 lỗi hiếm':dict(rho=(),p=.005),'8 bất khả đảo':dict(irr=(0,1,2)),'9 bất khả đảo, lỗi hiếm':dict(irr=(0,1,2),p=.005)}
G0=dict(p=.1,cp=.2,cs=.2,e=.05,lam=5,z=(0,1,2),rho=(0,1,2),seen=(),irr=(),dq=.5,cl='tuỳ ý')
if __name__=='__main__':
    nm=None
    for k,c in CA.items():
        d=vals(Env(**{**G0,**c}));K=['A thụ động','B tương tác','C chỉ hỏi trước','C chừa lại, giấu thông tin','C chỉ chừa lại','C tối ưu','luôn hỏi trước hết','C nợ dễ hỏng']
        if not nm:nm=1;print('chi phí kỳ vọng | '+' | '.join(K))
        print(k,'|',' | '.join(f'{d[x][0]:.3f}' for x in K))
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:R=list(ex.map(job,range(int(sys.argv[1])),chunksize=20))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'abc_tungphan.jsonl'),'w').write('\n'.join(json.dumps([a,b]) for a,b in R))
    V_=[(a,b) for a,b in R];R=[(a,{k:v[0] for k,v in b.items()}) for a,b in V_]
    D=[b for _,b in R];sg=lambda a,b:100*sum(d[a]<d[b]*.99-1e-9 for d in D)/len(D);tot=lambda a:sum(d[a] for d in D)/len(D)
    print(len(D),'môi trường ngẫu nhiên');print('chi phí TB:',{k:round(tot(k),3) for k in D[0]})
    print(f"B hơn A >1%: {sg('B tương tác','A thụ động'):.1f}% | C hơn B >1%: {sg('C tối ưu','B tương tác'):.1f}% | C=B=A: {100*sum(abs(d['C tối ưu']-d['A thụ động'])<1e-9 for d in D)/len(D):.1f}%")
    g=lambda a,b,D=D:sum(d[a]-d[b] for d in D)/len(D);print('lợi C so B',round(g('B tương tác','C tối ưu'),4),'| chỉ hỏi trước',round(g('B tương tác','C chỉ hỏi trước'),4),'| chỉ chừa lại',round(g('B tương tác','C chỉ chừa lại'),4),'| chừa lại nhưng giấu thông tin (chỉ giảm phạm vi)',round(g('B tương tác','C chừa lại, giấu thông tin'),4))
    T=[(a,b) for a,b in R if set(a['z'])<=set(a['rho'])|set(a['seen']) and a['cs']<=a['cp']];print('kiểm mệnh đề: hỏi sau luôn được và không đắt hơn:',len(T),'môi trường; hỏi trước vẫn hơn B:',sum(b['C chỉ hỏi trước']<b['B tương tác']-1e-9 for a,b in T))
    for t,f in(('có thông tin dễ hỏng',lambda a:not set(a['z'])<=set(a['rho'])|set(a['seen'])),('không có',lambda a:set(a['z'])<=set(a['rho'])|set(a['seen']))):
        for u,h in(('có bất khả đảo',lambda a:a['irr']),('không',lambda a:not a['irr'])):
            Q=[b for a,b in R if f(a) and h(a)];print(t,'|',u,'|',len(Q),'| A',round(sum(b['A thụ động'] for b in Q)/len(Q),3),'B',round(sum(b['B tương tác'] for b in Q)/len(Q),3),'C',round(sum(b['C tối ưu'] for b in Q)/len(Q),3),'| C hơn B >1%:',round(100*sum(b['C tối ưu']<b['B tương tác']*.99-1e-9 for b in Q)/len(Q),1),'%')
    for lo,hi in((.01,.03),(.03,.1),(.1,.5)):
        Q=[b for a,b in R if lo<=a['p']<hi];print('p trong',(lo,hi),'giảm chi phí C so B:',round(100*(1-sum(b['C tối ưu'] for b in Q)/sum(b['B tương tác'] for b in Q)),1),'%')
    print('thước đo TB | tổng chi phí | chi phí trước lỗi (=chi phí khi không lỗi) | quan sát thêm | có lỗi: ô sai còn lại | ô đúng bị phá | khôi phục trọn % | trạng thái không khớp cơ chế nào %')
    for k in V_[0][1]:
        m=[sum(b[k][i] for _,b in V_)/len(V_) for i in range(7)];pf=sum(a['p'] for a,_ in V_)/len(V_);print(f"{k:28s} {m[0]:.3f} | {m[1]:.3f} | {m[2]:.2f} | {m[3]/pf:.2f} | {m[4]/pf:.2f} | {100*m[5]/pf:.0f} | {100*m[6]/pf:.1f}")
