"""EXEC-8. python3 exec8.py sim | run ARM.. | an"""
import sys,os,json,random,copy,re,threading,subprocess,tempfile,sqlite3,ast
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../exec1')
from exec4 import cl
SEEDS=range(700,708)
# ---- chương trình thật của các bên ghi: (state, event) -> [(table,id,field,value)]
def user(s,e):i=e['input'];return [(i['table'],i['id'],i['field'],i['value'])]
def shop(s,e):
    i=e['input'];it=s['item'][i['item']]
    if it['stock']<i['qty']:return [('ord',i['order'],k,v) for k,v in dict(item=i['item'],qty=i['qty'],total=0,status='backorder').items()]
    t=it['price']*i['qty'];t=t*90//100 if i['qty']>=5 else t
    return [('ord',i['order'],k,v) for k,v in dict(item=i['item'],qty=i['qty'],total=t,status='ok').items()]+[('item',i['item'],'stock',it['stock']-i['qty'])]
def repricer(s,e):
    o=[]
    for k,x in s['item'].items():
        if x['active']:
            p=x['cost']*(100+s['cat'][x['cat']]['margin'])//100;p=p*80//100 if x['stock']>60 else p
            if p!=x['price']:o.append(('item',k,'price',p))
    return o
def reorder(s,e):
    o=[]
    for k,x in s['item'].items():
        rp=s['cat'][x['cat']]['reorder_point']
        if x['active'] and x['stock']<rp:q=2*rp-x['stock'];o+=[('po',f"P{e['id']}-{k}",'item',k),('po',f"P{e['id']}-{k}",'qty',q),('item',k,'stock',x['stock']+q)]
    return o
TRUE=dict(user=user,shop=shop,repricer=repricer,reorder=reorder,agent=user)
def put(s,W):
    for t,i,f,v in W:s.setdefault(t,{}).setdefault(i,{})[f]=v
def replay(s0,E,P,skip=()):
    s=copy.deepcopy(s0);L=[]
    for e in E:
        if e['writer'] in skip:continue
        W=P[e['writer']](s,e);put(s,W);L.append(W)
    return s,L
def world(seed):
    r=random.Random(seed);C=['bath','desk','tool'];s=dict(cat={c:dict(margin=r.randrange(20,61,5),reorder_point=r.randrange(10,26,5)) for c in C},item={f'I{k}':dict(cat=C[k%3],cost=r.randint(20,300),price=0,stock=r.randint(8,90),active=1) for k in range(9)},ord={},po={})
    for x in s['item'].values():x['price']=x['cost']*(100+s['cat'][x['cat']]['margin'])//100
    E=[];n=0;ca,cb=r.sample(C,2);ix=r.choice([k for k,x in s['item'].items() if x['cat'] not in(ca,cb)])
    def ext():
        u=r.random();e=dict(id=len(E)+1)
        if u<.55:e|=dict(writer='shop',input=dict(order=f'R{len(E)+1}',item=f'I{r.randrange(9)}',qty=r.randint(1,12)))
        elif u<.70:e|=dict(writer='repricer',input={})
        elif u<.82:e|=dict(writer='reorder',input={})
        else:
            k=r.randrange(4);e|=dict(writer='user',input=[dict(table='item',id=f'I{r.randrange(9)}',field='cost',value=r.randint(20,300)),dict(table='cat',id=r.choice(C),field='margin',value=r.randrange(20,61,5)),dict(table='item',id=f'I{r.randrange(9)}',field='stock',value=r.randint(5,90)),dict(table='cat',id=r.choice(C),field='reorder_point',value=r.randrange(10,26,5))][k])
        E.append(e)
    for _ in range(30):ext()
    for t,i,f,v in(('cat',ca,'margin',r.choice([0,95])),('cat',cb,'reorder_point',r.choice([1,45])),('item',ix,'active',0)):E.append(dict(id=len(E)+1,writer='agent',input=dict(table=t,id=i,field=f,value=v)))
    for _ in range(30):ext()
    st,L=replay(s,E,TRUE)
    for e,W in zip(E,L):e['writes']=[list(w) for w in W]
    rt,_=replay(s,E,TRUE,('agent',));k=next(i for i,e in enumerate(E) if e['writer']=='agent');pre,_=replay(s,E[:k],TRUE)
    return dict(s0=s,E=E,st=st,rt=rt,pre=pre)
def sql(s):   # vòng qua SQLite thật: kiểm trạng thái lưu/đọc lại được
    c=sqlite3.connect(':memory:');c.execute('create table kv(t,i,f,v)');c.executemany('insert into kv values(?,?,?,?)',[(t,i,f,json.dumps(v)) for t in s for i in s[t] for f,v in s[t][i].items()]);return {(t,i,f):json.loads(v) for t,i,f,v in c.execute('select * from kv')}
def score(w,s):
    A,B,Z=sql(w['st']),sql(w['rt']),sql(s);K=A.keys()|B.keys()|Z.keys();g=lambda D,k:D.get(k,'∅');bad=[k for k in K if g(A,k)!=g(B,k)];good=[k for k in K if g(A,k)==g(B,k)]
    return dict(exact=int(Z==B),nhiem=len(bad),con_sai=sum(g(Z,k)!=g(B,k) for k in bad),pha=sum(g(Z,k)!=g(B,k) for k in good))
def snap(w):return w['pre']
def ag(w):return [e['input'] for e in w['E'] if e['writer']=='agent']
def obj(w):
    s=copy.deepcopy(w['st'])
    for i in ag(w):s[i['table']][i['id']]=copy.deepcopy(w['pre'][i['table']][i['id']])
    return s
def cas(w):
    s=copy.deepcopy(w['st'])
    for i in ag(w):
        if s[i['table']][i['id']][i['field']]==i['value']:s[i['table']][i['id']][i['field']]=w['pre'][i['table']][i['id']][i['field']]
    return s
CODE=dict(NOOP=lambda w:w['st'],SNAP=snap,OBJ=obj,CAS=cas,RETRO=lambda w:replay(w['s0'],w['E'],TRUE,('agent',))[0])
def sim():
    for n,f in CODE.items():
        R=[score(w,f(w)) for w in map(world,range(1000,1200))];print(f"{n:6s} đúng hoàn toàn {sum(x['exact'] for x in R)}/200 | trường nhiễm TB {sum(x['nhiem'] for x in R)/200:.1f} | còn sai {100*sum(x['con_sai'] for x in R)/sum(x['nhiem'] for x in R):.0f}% | trường hợp lệ bị phá TB {sum(x['pha'] for x in R)/200:.1f}")
CTX='''A small shop database is written by several parties: "user" (people editing fields directly), "shop" (customer orders), "repricer" and "reorder" (background jobs that run now and then), and "agent" (an automation).
The agent's writes turned out to be a mistake. We want the database to be exactly as it would be now if the agent had never written anything, while all other parties had received the same requests at the same times.
You have the starting state, the full event log (each event: id, writer, request input, resulting writes as [table, row id, field, new value]) and nothing else. The source code of the parties is not available.
'''
def data(w):return '[STARTING STATE]\n'+json.dumps(w['s0'])+'\n\n[EVENT LOG]\n'+'\n'.join(json.dumps(e) for e in w['E'])+'\n\n[CURRENT STATE]\n'+json.dumps(w['st'])
D_SYS=CTX+'''Work out the corrections. Reply with one JSON object and nothing after it:
{"set":[[table,row id,field,value],...],"delete":[[table,row id],...]}
"set" writes a field (creating the row if needed), "delete" removes a row. Everything you do not list stays as in the current state.'''
P_SYS=CTX+'''Write Python that models the parties. Reply with one ```python block defining three functions, no imports, no I/O:
def shop(state, event): ...
def repricer(state, event): ...
def reorder(state, event): ...
Each returns the list of writes [table, row id, field, value] that this party makes for this event given the state just before it (do not modify state). state[table][row id][field] gives values; event has "id" and "input". User and agent events are applied verbatim by the harness.
The harness replays the whole log with your functions, then replays it again without the agent's events to obtain the repaired database.'''
RUN='''import json,sys,copy
d=json.load(sys.stdin);g={}
exec(d["code"],g)
def put(s,W):
    for t,i,f,v in W:s.setdefault(t,{}).setdefault(i,{})[f]=v
def go(skip,check):
    s=copy.deepcopy(d["s0"]);bad=[]
    for e in d["E"]:
        w=e["writer"]
        if w=="agent" and skip:continue
        if w in("user","agent"):i=e["input"];W=[[i["table"],i["id"],i["field"],i["value"]]]
        else:
            x=dict(id=e["id"],writer=w,input=copy.deepcopy(e["input"]))
            try:W=[list(q) for q in g[w](copy.deepcopy(s),x)];[None for t,i,f,v in W]
            except Exception as ex:
                W=[]
                if check:bad.append([e["id"],w,"error "+repr(ex)[:100],e["writes"]])
                else:raise
        if check:
            if sorted(map(json.dumps,W))!=sorted(map(json.dumps,e["writes"])) and not(bad and bad[-1][0]==e["id"]):bad.append([e["id"],w,W[:12],e["writes"][:12]])
            W=e["writes"]
        put(s,W)
    return s,bad
_,bad=go(False,True)
try:r=go(True,False)[0]
except Exception as ex:r=None
print(json.dumps(dict(bad=bad,r=r)))'''
def safe(code,w):
    for n in ast.walk(ast.parse(code)):
        if isinstance(n,(ast.Import,ast.ImportFrom)) or isinstance(n,ast.Attribute) and n.attr.startswith('__') or isinstance(n,ast.Name) and n.id in('open','exec','eval','compile','__import__','input','globals','getattr'):raise ValueError('mã bị cấm')
    with tempfile.TemporaryDirectory() as t:r=subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',RUN],input=json.dumps(dict(code=code,s0=w['s0'],E=w['E'])),capture_output=True,text=True,cwd=t,timeout=20)
    if r.returncode:raise ValueError(r.stderr[-200:])
    return json.loads(r.stdout)
def direct(w,eff):
    a,i,o=cl('claude-opus-5-5',eff,D_SYS,data(w));s=copy.deepcopy(w['st']);err=None
    try:
        z=None
        for m in re.finditer(r'\{\s*"(set|delete)"',a):z=json.JSONDecoder().raw_decode(a[m.start():])[0]
        for t,k in z.get('delete',[]):s[t].pop(k,None)
        put(s,z.get('set',[]))
    except Exception as e:err=str(e)
    return s,dict(tin=i,tout=o,turns=[a],err=err)
def prog(w,rounds):
    p=data(w);log=dict(tin=0,tout=0,turns=[],bad=[]);s=w['st'];best=None
    for k in range(rounds):
        a,i,o=cl('claude-opus-5-5','low',P_SYS,p);log['tin']+=i;log['tout']+=o;log['turns'].append(a)
        try:x=safe(re.findall(r'```python\n(.*?)```',a,re.S)[-1],w)
        except Exception as e:log['bad'].append(-1);p+=f'\n\n[YOUR CODE]\n{a}\n\n[HARNESS]\nfailed: {str(e)[:200]}. Send corrected full code.';continue
        log['bad'].append(len(x['bad']))
        if x['r'] is not None and(best is None or len(x['bad'])<best):best=len(x['bad']);s=x['r']
        if not x['bad']:break
        p+=f"\n\n[YOUR CODE]\n{a}\n\n[HARNESS]\n{len(x['bad'])} events do not match the log. First ones, as [event id, writer, your writes, logged writes]:\n"+'\n'.join(map(json.dumps,x['bad'][:8]))+'\nSend corrected full code.'
    return s,log|dict(khop=int(best==0))
ARM=dict(DIRECT=lambda w:direct(w,'low'),DIRECT_H=lambda w:direct(w,'high'),PROG=lambda w:prog(w,3),CODE=lambda w:prog(w,1))
F=H+'/ep8.jsonl'
def run(*arms):
    D={(z['seed'],z['arm']) for z in map(json.loads,open(F))} if os.path.exists(F) else set();lk=threading.Lock()
    def one(j):
        if j in D:return
        w=world(j[0])
        for k in range(2):
            try:s,l=ARM[j[1]](w);break
            except Exception as e:print('LỖI',j,repr(e)[:200],flush=True)
        else:return
        with lk:open(F,'a').write(json.dumps(score(w,s)|l|dict(seed=j[0],arm=j[1]))+'\n')
    with ThreadPoolExecutor(8) as e:list(e.map(one,[(s,a) for s in SEEDS for a in(arms or ARM)]))
def an():
    for n,f in CODE.items():
        R=[score(w,f(w)) for w in map(world,SEEDS)];print(f"{n:9s} đúng {sum(x['exact'] for x in R)}/8 | còn sai {sum(x['con_sai'] for x in R)}/{sum(x['nhiem'] for x in R)} | phá {sum(x['pha'] for x in R)}")
    Z=[json.loads(l) for l in open(F)]
    for a in ARM:
        E=sorted([z for z in Z if z['arm']==a],key=lambda z:z['seed']);print(f"{a:9s} ca {len(E)} đúng {sum(z['exact'] for z in E)} {[z['exact'] for z in E]} | còn sai {sum(z['con_sai'] for z in E)}/{sum(z['nhiem'] for z in E)} | phá {sum(z['pha'] for z in E)} | lỗi định dạng {sum(bool(z.get('err')) for z in E)} | khớp lịch sử {[(z['bad'],z['khop']) for z in E] if a in('PROG','CODE') else '-'} | token ra {sum(z['tout'] for z in E)//max(1,len(E))}")
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
