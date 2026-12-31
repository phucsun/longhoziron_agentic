"""EXEC-12. python3 exec12.py kiem | run | an | X PHAN TONG"""
import sys,os,json,inspect,threading,subprocess,tempfile,time,random,re,copy
from concurrent.futures import ThreadPoolExecutor
import exec8 as X,exec11 as Y
F=X.H+'/ep12.jsonl'
def L3():
    B=dict(bath=(4,8,5,12),desk=(6,10,10,20),tool=(3,9,8,15));CL=dict(bath=(45,20,75,35),desk=(60,15,80,30),tool=(50,10,70,25));RE=dict(bath=(2,50),desk=(3,40),tool=(2,30));RV=dict(bath=1500,desk=2200,tool=1000)
    def shop(s,e):
        i=e['input'];it=s['item'][i['item']];c=it['cat'];q=i['qty'];R=lambda d:[('ord',i['order'],k,v) for k,v in d.items()]
        if it['stock']<q:return R(dict(item=i['item'],qty=q,total=0,status='backorder'))
        a,b,p1,p2=B[c];t=it['price']*q
        if q>=b:t=t*(100-p2)//100
        elif q>=a:t=t*(100-p1)//100
        return R(dict(item=i['item'],qty=q,total=t,status='review' if t>=RV[c] else 'ok'))+[('item',i['item'],'stock',it['stock']-q)]
    def repricer(s,e):
        o=[]
        for k,x in s['item'].items():
            if x['active']:
                a,p1,b,p2=CL[x['cat']];p=x['cost']*(100+s['cat'][x['cat']]['margin'])//100
                if x['stock']>b:p=p*(100-p2)//100
                elif x['stock']>a:p=p*(100-p1)//100
                if p!=x['price']:o.append(('item',k,'price',p))
        return o
    def reorder(s,e):
        o=[]
        for k,x in s['item'].items():
            rp=s['cat'][x['cat']]['reorder_point'];m,cap=RE[x['cat']]
            if x['active'] and x['stock']<rp:q=min(m*rp-x['stock'],cap);o+=[('po',f"P{e['id']}-{k}",'item',k),('po',f"P{e['id']}-{k}",'qty',q),('item',k,'stock',x['stock']+q)]
        return o
    return dict(user=X.user,agent=X.user,shop=shop,repricer=repricer,reorder=reorder)
def DR(cut):
    def shop(s,e):
        W=X.shop(s,e)
        if e['id']<cut or e['input']['qty']<5:return W
        i=e['input'];it=s['item'][i['item']];return [(t,k,f,it['price']*i['qty']*75//100 if f=='total' and v else v) for t,k,f,v in W]
    def repricer(s,e):
        if e['id']<cut:return X.repricer(s,e)
        o=[]
        for k,x in s['item'].items():
            if x['active']:
                p=x['cost']*(100+s['cat'][x['cat']]['margin'])//100;p=p*80//100 if x['stock']>40 else p
                if p!=x['price']:o.append(('item',k,'price',p))
        return o
    return dict(X.TRUE,shop=shop,repricer=repricer)
def mech(ph,seed,n):return L3() if ph=='C' else DR(random.Random(seed).randrange(n//2+15,n-40)) if ph=='D' else X.TRUE
def world(ph,seed,n,P=None):
    src=inspect.getsource(X.world);g=dict(vars(X));g['TRUE']=P or mech(ph,seed,n);exec(src.replace('range(30)',f'range({n//2})'),g);return g['world'](seed)
loc=threading.local()
def cl(m,e,s,p):
    t0=time.time()
    with tempfile.TemporaryDirectory() as t:r=subprocess.run(['claude','-p','--safe-mode','--tools','','--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--system-prompt',s,'--model',m,'--effort',loc.eff,'--output-format','json'],input=p,capture_output=True,text=True,cwd=t,timeout=900);z=json.loads(r.stdout)
    if z.get('is_error') or not z.get('result'):raise RuntimeError('lượt gọi hỏng: '+str(z.get('result'))[:200])
    u=z['usage'];loc.u.append(dict(giay=round(time.time()-t0,1),api=z.get('duration_api_ms'),usd=z.get('total_cost_usd'),turns=z.get('num_turns'),usage=u));return z['result'],u['input_tokens']+u['cache_creation_input_tokens']+u['cache_read_input_tokens'],u['output_tokens']
JOBS=[('F',n,s,'DIRECT','low') for n in(240,480) for s in range(800,805)]+[('F',60,s,'PROG','high') for s in range(700,708)]+[(p,240,s,a,'high') for p,S in(('C',range(820,825)),('D',range(840,845))) for s in S for a in('DIRECT','PROG')]
def run():
    D={(z['ph'],z['n'],z['seed'],z['arm'],z['eff']) for z in map(json.loads,open(F))} if os.path.exists(F) else set();lk=threading.Lock();X.cl=cl;hong=[0]
    def one(j):
        if j in D or hong[0]>=6:return
        ph,n,s,a,ef=j;w=world(ph,s,n);loc.eff=ef;loc.u=[]
        for _ in range(2):
            try:st,l=X.prog(w,3) if a=='PROG' else X.direct(w,ef);z=X.score(w,st)|l;break
            except subprocess.TimeoutExpired:z=dict(exact=0,qua_han=1,tout=0,tin=0,turns=[]);break
            except Exception as e:hong[0]+=1;print('LỖI',j,str(e)[:250],flush=True)
        else:return
        with lk:open(F,'a').write(json.dumps(z|dict(ph=ph,n=n,seed=s,arm=a,eff=ef,do=loc.u))+'\n')
    with ThreadPoolExecutor(6) as e:list(e.map(one,JOBS))
def an():
    Z=[json.loads(l) for l in open(F)]
    for ph,n,a,ef in sorted({(z['ph'],z['n'],z['arm'],z['eff']) for z in Z}):
        E=sorted([z for z in Z if (z['ph'],z['n'],z['arm'],z['eff'])==(ph,n,a,ef)],key=lambda z:z['seed']);U=[u for z in E for u in z['do']];m=len(E);k=lambda f:sum(map(f,U))/m
        print(f"{ph} N={n} {a} {ef} | đúng {sum(z['exact'] for z in E)}/{m} | ra {k(lambda u:u['usage']['output_tokens']):.0f} (suy nghĩ {k(lambda u:u['usage'].get('output_tokens_details',{}).get('thinking_tokens',0)):.0f}) | vào mới {k(lambda u:u['usage']['input_tokens']+u['usage']['cache_creation_input_tokens']):.0f} cache {k(lambda u:u['usage']['cache_read_input_tokens']):.0f} | lượt {len(U)/m:.1f} | giây {k(lambda u:u['giay']):.0f} | USD quy đổi {k(lambda u:u['usd'] or 0):.3f} | lệch lịch sử {[z.get('bad') for z in E] if a=='PROG' else '-'} | quá hạn {sum(bool(z.get('qua_han')) for z in E)}")
def Xn(p,n):
    Z=[z for z in map(json.loads,open(F)) if z['ph'] in 'CD' and z['arm']=='PROG' and z.get('khop')]
    for i,z in enumerate(Z):
        if i%int(n)!=int(p):continue
        P=mech(z['ph'],z['seed'],z['n']);w=world(z['ph'],z['seed'],z['n'],P);c=Y.inst(Y.code(z));V=[world(z['ph'],s,60,P) for s in range(6000,6030)]
        if z['ph']=='D':  # vết mới dùng số thứ tự sự kiện nối vào sau vết cũ, để nằm ở chế độ sau khi đổi
            V=[]
            for s in range(6000,6030):
                v=world('D',s,60,DR(-1))
                for e in v['E']:e['id']+=1000
                Q={**DR(-1)};st,L=X.replay(v['s0'],v['E'],Q)
                for e,W in zip(v['E'],L):e['writes']=[list(q) for q in W]
                v['st']=st;v['rt']=X.replay(v['s0'],v['E'],Q,('agent',))[0];V.append(v)
        O=Y.runs([dict(code=c,s0=w['s0'],E=w['E'],skip=[],check=1,log=1)]+[dict(code=c,s0=v['s0'],E=v['E'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'],check=0,log=1) for v in V])
        for k,(v,o) in enumerate(zip(V,O[1:])):print(json.dumps([z['ph'],z['seed'],k,o['s']==json.loads(json.dumps(v['rt'])),len(Y.flags(O[0]['log'],o['log'])),o['err']]))
def kiem():
    for ph,n,s in(('C',240,820),('D',240,840),('F',60,700)):
        P=mech(ph,s,n);w=world(ph,s,n,P);print(ph,X.score(w,w['st'])['nhiem'],'oracle',X.score(w,X.replay(w['s0'],w['E'],P,('agent',))[0])['exact'],'chương trình cơ chế GỐC lệch',sum(json.dumps(X.TRUE[e['writer']](X.replay(w['s0'],w['E'][:i],P)[0],e))!=json.dumps(e['writes']) and json.dumps([list(q) for q in X.TRUE[e['writer']](X.replay(w['s0'],w['E'][:i],P)[0],e)])!=json.dumps(e['writes']) for i,e in enumerate(w['E'])))
if __name__=='__main__':(Xn if sys.argv[1]=='X' else globals()[sys.argv[1]])(*sys.argv[2:])
