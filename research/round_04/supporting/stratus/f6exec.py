"""F6: chọn CAN THIỆP thay vì chọn ô. Mỗi ghi sai a của agent được bù tại thời điểm tau_a trong [t_a, bây giờ]. tau=t_a: như chưa từng ghi; tau=bây giờ: chỉ trả lại ô.
R(tau) là trạng thái thật sự đạt được của hệ thống. Tìm tau sớm nhất mà R(tau) được chứng nhận TRỌN (một trạng thái, không TOP)."""
exec(F4BSRC)
def val(s0,E,a,t):
    i=a['input'];v=s0[i['table']][i['id']][i['field']]
    for e in E[:t]:
        if e['writer']!='agent':
            for q in e['writes']:
                if q[0]==i['table'] and q[1]==i['id'] and q[2]==i['field']:v=q[3]
    return v
def world6(s0,E,tau):
    out=[];sk=set();ins=collections.defaultdict(list)
    for a,t in tau:
        p=next(n for n,e in enumerate(E) if e['id']==a)
        if t<=p:sk.add(a)
        else:i=E[p]['input'];ins[t].append(dict(id=f'C{a}',writer='user',input=dict(table=i['table'],id=i['id'],field=i['field'],value=val(s0,E,E[p],t)),writes=[]))
    for n,e in enumerate(E):out+=ins[n];out.append(e)
    return out+ins[len(E)],sk
def main6():
    import time
    tab={'repricer':['item'],'reorder':['item']}
    for j in json.load(sys.stdin):
        r={};t0=time.time();G,ns=build(j['code']);E=j['E'];logs=j['hist']+[[j['s0'],E]];box,Z,rf=learn3(G,ns,logs,3000);O=obs(j['s0'],E,tab);box=box or {};foot={}
        for s0,EE in logs:
            for e in EE:
                if e['writer'] not in('user','agent'):
                    foot.setdefault(e['writer'],set())
                    for k,A,S,q in units(s0,e,e['writes'],tab.get(e['writer'])):foot[e['writer']].update(pat(z,e,k) for z in q)
        L=[(a,[e if e['writer'] not in rf else dict(e,writer='user') for e in EE]) for a,EE in logs];PB,PZ=point(box,j['ops'],'gan'),occam(Z,box,j['ops']);H=dom(G,ns,L,PB,Z,tab,j['cap'],rf) if '*' not in rf else {}
        ag=[(n,e['id']) for n,e in enumerate(E) if e['writer']=='agent'];N=len(E)
        def run(tau,m):
            EE,sk=world6(j['s0'],E,tau);g=m in('mot','mm')
            try:Q=query4(G,ns,j['s0'],EE,sk,PB if g else box,PZ if g else Z,tab,rf,O,H,foot,j['cap'],2 if g else j['width'],m)
            except Over:return None
            if len({json.dumps(q,sort_keys=True) for q in Q})>1 or any(v==TOP for t in Q[0].values() for x in t.values() for v in x.values()):return None
            return Q[0]
        for m in('khong','mien','mm','tap','mot'):
            t1=time.time();tau={a:N for _,a in ag};best=run(list(tau.items()),m);nq=1
            for n,a in ag:
                for t in range(n,N):
                    q=run(list({**tau,a:t}.items()),m);nq+=1
                    if q is not None:tau[a]=t;best=q;break
            r[m]=dict(tau=[[a,tau[a],n] for n,a in ag],s=best,nq=nq,ms=round(1000*(time.time()-t1)))
            q=run([(a,n) for n,a in ag],m);r[m]['tron']=q
        print(json.dumps(r),flush=True)
main6()
