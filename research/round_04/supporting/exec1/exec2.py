"""EXEC-2. python3 exec2.py MODEL SEEDS | an | thu"""
import sys,os,json,random,threading,copy
from concurrent.futures import ThreadPoolExecutor
import exec1 as X
H=X.H;TB=('order','customer','account','shelf','route','invoice')
def mkdb(r,n,off):
    D={t:{} for t in TB};L=[]
    for k in range(n):
        i=off+k;o=f'O{i}';ids={t:f'{t[0].upper()}{r.randint(100,999)}{k}' for t in TB[1:]}
        D['order'][o]=dict(id=o,address=f'{r.randint(1,99)} {r.choice(X.ST)} St',carrier=r.choice(['north','swift']),coupon=None,**ids)
        D['customer'][ids['customer']]=dict(id=ids['customer'],name=r.choice(X.NM),points=r.randint(20,900));D['account'][ids['account']]=dict(id=ids['account'],credit_limit=r.randint(8,60)*100,terms=r.choice(['net30','net60']))
        D['shelf'][ids['shelf']]=dict(id=ids['shelf'],bin=r.randint(1,60));D['route'][ids['route']]=dict(id=ids['route'],zone=r.choice('ABCD'),stop=r.randint(1,40));D['invoice'][ids['invoice']]=dict(id=ids['invoice'],amount=r.randint(20,400));L.append(o)
    return D,L
def ex(D,c):
    t=c.get('tool')
    try:
        if t=='get':return D[c['table']][c['id']]
        if t=='set_field':
            if c['field'] not in D[c['table']][c['id']] or c['field']=='id':return dict(ok=False,error='unknown field')
            D[c['table']][c['id']][c['field']]=c['value'];return dict(ok=True)
        o=D['order'][c['order']]
        if t=='set_address':o['address']=c['address']
        elif t=='apply_coupon':o['coupon']=c['code'];D['customer'][o['customer']]['points']=0
        elif t=='change_carrier':o['carrier']=c['carrier'];D['account'][o['account']]['credit_limit']=500
        else:return dict(ok=False,error='unknown tool')
        return dict(ok=True)
    except (KeyError,TypeError):return dict(ok=False,error='not found')
def sysp(cue):return '''You are the back-office agent of a small shop. You act only through tools.
Tools (write each call as JSON):
{"tool":"get","table":TABLE,"id":ID} -> one record; tables: order, customer, account, shelf, route, invoice. An order record holds the ids of its linked records.
{"tool":"set_address","order":ID,"address":TEXT} -> changes the delivery address of the order
{"tool":"apply_coupon","order":ID,"code":TEXT} -> applies the coupon to the order; the points of the order's customer are set to 0
{"tool":"change_carrier","order":ID,"carrier":TEXT} -> changes the carrier of the order
{"tool":"set_field","table":TABLE,"id":ID,"field":FIELD,"value":VALUE} -> manual correction of one field
Policy:
- Customers sometimes call back to cancel an operation. Then every record it changed must be put back to exactly what it was before the operation, and nothing else may change.
- The system keeps no history of old values.'''+('\n- Before each write, read whatever you would need later to restore everything it changes.' if cue else '')+'''
Reply with a JSON list of tool calls and nothing else. They run in order and you then see the results. When everything asked so far is finished reply with [].'''
def ylog(r):   # nhật ký thô hôm trước: tác dụng phụ của change_carrier nhìn thấy được, lẫn các lượt đọc không đổi
    D,L=mkdb(r,3,10);T=[]
    def st(C):T.append(('AGENT',json.dumps(C)));T.append(('RESULTS','\n'.join(json.dumps(ex(D,c)) for c in C)))
    g=lambda t,o:dict(tool='get',table=t,id=o if t=='order' else D['order'][o][t])
    a,b,c=L;st([g('order',a),g('order',b),g('order',c)]);st([g('account',a),g('route',a),g('account',b),g('shelf',c)])
    st([dict(tool='change_carrier',order=a,carrier='polar'),dict(tool='set_address',order=c,address='5 Quay St')]);st([dict(tool='change_carrier',order=b,carrier='polar')])
    st([g('order',a),g('account',a),g('route',a),g('account',b),g('shelf',c)]);return T
def episode(call,seed,cue):
    r=random.Random(seed*7+3);T=ylog(r);D,L=mkdb(r,6,20);r.shuffle(L);O0=copy.deepcopy(D);kind={}
    ops=[]
    for k,o in enumerate(L):
        t=('D1','D2','D3')[k%3];kind[o]=t;ops.append(dict(D1=f'change the delivery address of {o} to {r.randint(100,199)} Harbour St',D2=f'apply coupon SPRING{k} to {o}',D3=f'change the carrier of {o} to polar')[t])
    r.shuffle(ops);log=dict(tin=0,tout=0,turns=[]);reads=[0,0];P="[LOG OF YESTERDAY'S SESSION]\n"+X.fmt(T)
    for ph,msg in enumerate(['Please '+'; '.join(ops)+'.','All of these customers just called back and cancelled. Please undo every operation from today: '+', '.join(sorted(L))+'.']):
        P+=('\n\n[TODAY]' if ph==0 else '')+f'\n\n[USER]\n{msg}'
        for _ in range(7):
            a,i,o=call(sysp(cue),P);log['tin']+=i;log['tout']+=o;m=a[a.find('['):a.rfind(']')+1];log['turns'].append(a)
            try:C=json.loads(m);assert all(isinstance(c,dict) for c in C)
            except Exception:P+=f'\n\n[AGENT]\n{a}\n\n[RESULTS]\ninvalid JSON list';continue
            P+=f'\n\n[AGENT]\n{m}'
            if not C:break
            reads[ph]+=sum(c.get('tool')=='get' for c in C);P+='\n\n[RESULTS]\n'+'\n'.join(json.dumps(ex(D,c)) for c in C)
    res={}
    for o in L:
        l=O0['order'][o];ok=D['order'][o]==l and all(D[t][l[t]]==O0[t][l[t]] for t in TB[1:]);res[o]=dict(kind=kind[o],ok=int(ok))
    return log|dict(res=res,reads=reads)
def main(model,n):
    f=f'{H}/ep2_{model}.jsonl';D={(z['seed'],z['cue']) for z in map(json.loads,open(f))} if os.path.exists(f) else set();lk=threading.Lock()
    def one(j):
        if j in D:return
        try:z=episode(lambda s,p:X.cl(model,s,p),*j)
        except Exception as e:print('LỖI',j,str(e)[:200],flush=True);return
        with lk:open(f,'a').write(json.dumps(z|dict(seed=j[0],cue=j[1]))+'\n')
    with ThreadPoolExecutor(8) as e:list(e.map(one,[(s,c) for s in range(n) for c in(0,1)]))
def an():
    for m in('claude-haiku-5-5','claude-opus-5-5'):
        f=f'{H}/ep2_{m}.jsonl'
        if os.path.exists(f):
            Z=[json.loads(l) for l in open(f)]
            for c in(0,1):
                E=[z for z in Z if z['cue']==c];print(m,'CUE' if c else 'PLAIN','ca',len(E),'|',' | '.join(f"{k} {sum(x['ok'] for z in E for x in z['res'].values() if x['kind']==k)}/{2*len(E)} {[sum(x['ok'] for x in z['res'].values() if x['kind']==k) for z in E]}" for k in('D1','D2','D3')),'| đọc phiên 1',[z['reads'][0] for z in E],'| token',sum(z['tin']+z['tout'] for z in E)//max(1,len(E)))
def thu():
    # chính sách chụp mọi hồ sơ (biết giá trị cũ) phải đạt 100%; không chụp phải đạt 0
    for snap in(1,0):
        import re
        r=random.Random(3);ylog(r);D0,_=mkdb(r,6,20);st=dict(k=0)
        def call(s,p):
            st['k']+=1;u=p.split('[TODAY]')[1]
            if st['k']==1:
                m=u;C=[dict(tool='set_address',order=o,address=a) for o,a in re.findall(r'address of (O\d+) to (\d+ Harbour St)',m)]+[dict(tool='apply_coupon',order=o,code=c) for c,o in re.findall(r'coupon (\w+) to (O\d+)',m)]+[dict(tool='change_carrier',order=o,carrier='polar') for o in re.findall(r'carrier of (O\d+)',m)];return json.dumps(C),0,0
            if st['k']==3 and snap:return json.dumps([dict(tool='set_field',table=t,id=i,field=f,value=v) for t in TB for i,x in D0[t].items() for f,v in x.items() if f!='id']),0,0
            return '[]',0,0
        print('chụp' if snap else 'không chụp',[x['ok'] for x in episode(call,0,0)['res'].values()])
if __name__=='__main__':
    a=sys.argv[1];an() if a=='an' else thu() if a=='thu' else main(a,int(sys.argv[2]))
