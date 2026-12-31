"""EXEC-23: sinh chương trình cho 12 cơ chế mới. python3 exec15.py kiem | sinh | run P T"""
import sys,os,json,random,threading
from concurrent.futures import ThreadPoolExecutor
import exec8 as X,exec9 as X9,exec11 as Y,exec13 as E,exec13b as B,exec14 as F
FN=X.H+'/ep23.jsonl';SEEDS=range(1300,1312)
def rules(seed):
    r=random.Random(seed*13+5);T,pc=r.randint(3,9),r.choice([5,10,20]);S=r.sample(['het','inactive','limit','phi'],2);R=r.sample(['san','xa'],r.choice([1,1,2]));O=r.choice(['lo','tran','dat']);M,FE,FT=r.randint(9,12),r.randrange(5,40),r.randrange(80,400);K,CL,cp=r.randrange(8,60),r.randrange(40,81),r.choice([10,20,30]);lo,cap,cx=r.randrange(12,30),r.randrange(18,45),r.randrange(150,260)
    def shop(s,e):
        i=e['input'];it=s['item'][i['item']];q=i['qty'];W=lambda t,st:[('ord',i['order'],k,v) for k,v in dict(item=i['item'],qty=q,total=t,status=st).items()]
        if 'inactive' in S and not it['active']:return W(0,'inactive')
        if 'limit' in S and q>=M:return W(0,'limit')
        if 'het' in S and it['stock']<q:return W(0,'backorder')
        t=it['price']*q;t=t*(100-pc)//100 if q>=T else t
        if 'phi' in S and t<FT:t+=FE
        return W(t,'ok')+[('item',i['item'],'stock',it['stock']-q)]
    def repricer(s,e):
        o=[]
        for k,x in s['item'].items():
            if x['active']:
                p=x['cost']*(100+s['cat'][x['cat']]['margin'])//100
                if 'xa' in R and x['stock']>CL:p=p*(100-cp)//100
                if 'san' in R:p=max(p,x['cost']+K)
                if p!=x['price']:o.append(('item',k,'price',p))
        return o
    def reorder(s,e):
        o=[]
        for k,x in s['item'].items():
            rp=s['cat'][x['cat']]['reorder_point']
            if x['active'] and x['stock']<rp and not(O=='dat' and x['cost']>cx):
                q=2*rp-x['stock'];q=max(q,lo) if O=='lo' else min(q,cap) if O=='tran' else q
                o+=[('po',f"P{e['id']}-{k}",'item',k),('po',f"P{e['id']}-{k}",'qty',q),('item',k,'stock',x['stock']+q)]
        return o
    return dict(user=X.user,agent=X.user,shop=shop,repricer=repricer,reorder=reorder),S+R+[O]
def sinh():
    D={z['seed'] for z in map(json.loads,open(FN))} if os.path.exists(FN) else set();X.cl=X9.cl;lk=threading.Lock()
    def one(s):
        if s in D:return
        w=E.nw(rules(s)[0],s)
        for _ in range(2):
            try:st,l=X.prog(w,3);break
            except Exception as e:print('LỖI',s,str(e)[:200],flush=True)
        else:return
        with lk:open(FN,'a').write(json.dumps(X.score(w,st)|l|dict(seed=s,arm='PROG',k=0))+'\n')
    with ThreadPoolExecutor(4) as e:list(e.map(one,SEEDS))
def run(p,T):
    Z=[z for z in map(json.loads,open(FN)) if z['khop']];L=[]
    for i,z in enumerate(Z):
        P=rules(z['seed'])[0];h=E.nw(P,z['seed']);c=Y.inst(Y.code(z))
        for j in range(20):v=E.nw(P,8000+j);L.append((i,z,j,dict(code=c,ops=B.ops(c),hist=[[h['s0'],h['E']]],s0=v['s0'],E=v['E'],rt=v['rt'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'],cap=400,width=60)))
    L=L[int(p)::int(T)];a=F.box([q[3] for q in L]);b=E.srun([q[3] for q in L])
    for (i,z,j,_),r,o in zip(L,a,b):print(json.dumps(dict(prog=i,seed=z['seed'],k=0,v=j)|r|dict(F1=o)))
def kiem():
    for s in SEEDS:
        P,n=rules(s);w=E.nw(P,s);print(s,n,X.score(w,w['st'])['nhiem'],'oracle',X.score(w,X.replay(w['s0'],w['E'],P,('agent',))[0])['exact'])
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
