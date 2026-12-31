"""EXEC-10. python3 exec10.py kiem | run | an"""
import sys,os,json,random,copy,inspect,threading
from concurrent.futures import ThreadPoolExecutor
import exec8 as X
F=X.H+'/ep10.jsonl';SEEDS=range(900,910)
def rules(seed):
    r=random.Random(seed*7+1);T,pc,CL,cp,RV,CAP=r.randint(4,10),r.choice([5,10,20]),r.randrange(40,81),r.choice([10,20,30]),r.randrange(800,2500),r.randrange(20,60);hit=set()
    def shop(s,e):
        i=e['input'];it=s['item'][i['item']];R=lambda d:[('ord',i['order'],k,v) for k,v in d.items()]
        if it['stock']<i['qty']:hit.add('backorder');return R(dict(item=i['item'],qty=i['qty'],total=0,status='backorder'))
        t=it['price']*i['qty']
        if i['qty']>=T:t=t*(100-pc)//100;hit.add('bulk')
        if t>=RV:hit.add('review')
        return R(dict(item=i['item'],qty=i['qty'],total=t,status='review' if t>=RV else 'ok'))+[('item',i['item'],'stock',it['stock']-i['qty'])]
    def repricer(s,e):
        o=[]
        for k,x in s['item'].items():
            if x['active']:
                p=x['cost']*(100+s['cat'][x['cat']]['margin'])//100
                if x['stock']>CL:p=p*(100-cp)//100;hit.add('clear')
                if p!=x['price']:o.append(('item',k,'price',p))
        return o
    def reorder(s,e):
        o=[]
        for k,x in s['item'].items():
            rp=s['cat'][x['cat']]['reorder_point']
            if x['active'] and x['stock']<rp:
                q=2*rp-x['stock']
                if q>CAP:q=CAP;hit.add('cap')
                hit.add('reorder');o+=[('po',f"P{e['id']}-{k}",'item',k),('po',f"P{e['id']}-{k}",'qty',q),('item',k,'stock',x['stock']+q)]
        return o
    return dict(user=X.user,agent=X.user,shop=shop,repricer=repricer,reorder=reorder),hit,dict(T=T,pc=pc,CL=CL,cp=cp,RV=RV,CAP=CAP)
def world(seed):
    P,hit,par=rules(seed);g=dict(vars(X));g['TRUE']=P;exec(inspect.getsource(X.world),g);w=g['world'](seed)
    hit.clear();X.replay(w['s0'],w['E'],P);a=set(hit);hit.clear();X.replay(w['s0'],w['E'],P,('agent',));w['moi']=sorted(set(hit)-a);w['par']=par;w['P']=P;return w
def clean(w):return {k:v for k,v in w.items() if k not in('P','moi','par')}
def run():
    D={(z['seed'],z['arm'],z['k']) for z in map(json.loads,open(F))} if os.path.exists(F) else set();lk=threading.Lock()
    def one(j):
        if j in D:return
        s,a,k=j;w=clean(world(s))
        for _ in range(2):
            try:st,l=X.prog(w,3) if a=='PROG' else X.direct(w,'high');break
            except Exception as e:print('LỖI',j,repr(e)[:200],flush=True)
        else:return
        with lk:open(F,'a').write(json.dumps(X.score(w,st)|l|dict(seed=s,arm=a,k=k,state=sorted([list(q)+[v] for q,v in X.sql(st).items()],key=str)))+'\n')
    with ThreadPoolExecutor(8) as e:list(e.map(one,[(s,a,k) for s in SEEDS for a,n in(('PROG',4),('DIRECT_H',3)) for k in range(n)]))
def an():
    Z=[json.loads(l) for l in open(F)];T={}
    for a in('PROG','DIRECT_H'):
        C=[]
        for s in SEEDS:
            E=[z for z in Z if z['seed']==s and z['arm']==a];K=[z for z in E if a!='PROG' or z['khop']];u=len({json.dumps(z['state']) for z in K});g='thống nhất' if len(K)>1 and u==1 else 'bất đồng' if u>1 else 'thiếu mẫu'
            C.append((g,sum(z['exact'] for z in K),len(K)));w=world(s);print(a,s,f"mẫu {len(E)} khớp {len(K)} đúng {[z['exact'] for z in E]} | {u} kết quả | {g} | luật mới trong phản thực {w['moi']} | sai/phá {[(z['con_sai'],z['pha']) for z in E]}")
        for g in('thống nhất','bất đồng','thiếu mẫu'):
            Q=[c for c in C if c[0]==g];print(f"  {a} {g}: {len(Q)} hạt, mẫu đúng {sum(c[1] for c in Q)}/{sum(c[2] for c in Q)}"+(f", hạt đúng {sum(c[1]==c[2] for c in Q)}" if g=='thống nhất' else ''))
        E=[z for z in Z if z['arm']==a];print(f"  {a} tổng đúng {sum(z['exact'] for z in E)}/{len(E)} token ra {sum(z['tout'] for z in E)//max(1,len(E))}")
def kiem():
    for s in SEEDS:w=world(s);print(s,w['par'],'nhiễm',X.score(w,w['st'])['nhiem'],'| oracle',X.score(w,X.replay(w['s0'],w['E'],w['P'],('agent',))[0])['exact'],'| luật mới ở phản thực',w['moi'])
if __name__=='__main__':globals()[sys.argv[1]]()
