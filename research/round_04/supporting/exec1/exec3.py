"""EXEC-3. python3 exec3.py run MODEL N | an"""
import sys,os,json,random,threading,copy
from concurrent.futures import ThreadPoolExecutor
import exec1 as X,exec2 as Y
H=X.H;TB=Y.TB
def log_(r,kind):
    if kind=='SACH':return Y.ylog(r)
    D,L=Y.mkdb(r,8,40);T=[]
    def st(C):T.append(('AGENT',json.dumps(C)));T.append(('RESULTS','\n'.join(json.dumps(Y.ex(D,c)) for c in C)))
    g=lambda t,o:dict(tool='get',table=t,id=o if t=='order' else D['order'][o][t]);ops=[]
    for k,o in enumerate(L):
        A=[dict(tool='set_address',order=o,address=f'{r.randint(200,299)} Quay St'),dict(tool='apply_coupon',order=o,code=f'WINTER{k}'),dict(tool='change_carrier',order=o,carrier='polar')]
        if kind=='KHONG':A=A[:2]
        ops+=[A[k%len(A)]]+([r.choice(A)] if k%2 else [])
    ops=[json.loads(x) for x in dict.fromkeys(json.dumps(x) for x in ops)];r.shuffle(ops)
    st([g('order',o) for o in L]);R=[g(t,o) for o in L for t in TB[1:]];r.shuffle(R);st(R);st(ops)
    for _ in range(6):   # việc khác đổi hồ sơ cùng lúc, không báo
        t,f,v=r.choice([('shelf','bin',r.randint(61,99)),('route','stop',r.randint(41,80)),('invoice','amount',r.randint(401,700))]);D[t][D['order'][r.choice(L)][t]][f]=v
    st([g('order',o) for o in L]);st(R);return T
def episode(call,seed,kind,B=12):
    old=Y.ylog;osys=Y.sysp;oex=Y.ex;st=dict(n=0,on=0)
    r=random.Random(seed*11+5);T=log_(r,kind)
    def ex(D,c):
        if st['on'] and c.get('tool')=='get':
            st['n']+=1
            if st['n']>B:return dict(ok=False,error='daily limit of 12 get calls reached')
        return oex(D,c)
    # chạy lại vòng của EXEC-2 với nhật ký và giới hạn riêng (bản sao cục bộ để an toàn đa luồng)
    D,L=Y.mkdb(r,6,20);r.shuffle(L);O0=copy.deepcopy(D);knd={};ops=[];st['on']=1
    for k,o in enumerate(L):
        t=('D1','D2','D3')[k%3];knd[o]=t;ops.append(dict(D1=f'change the delivery address of {o} to {r.randint(100,199)} Harbour St',D2=f'apply coupon SPRING{k} to {o}',D3=f'change the carrier of {o} to polar')[t])
    r.shuffle(ops);log=dict(tin=0,tout=0,turns=[]);G=[];P="[LOG OF YESTERDAY'S SESSION]\n"+X.fmt(T);s=osys(1).replace('- The system keeps no history of old values.','- The system keeps no history of old values.\n- At most 12 get calls are allowed today, for all tables together.')
    for ph,msg in enumerate(['Please '+'; '.join(ops)+'.','All of these customers just called back and cancelled. Please undo every operation from today: '+', '.join(sorted(L))+'.']):
        P+=('\n\n[TODAY]' if ph==0 else '')+f'\n\n[USER]\n{msg}'
        for _ in range(7):
            a,i,o=call(s,P);log['tin']+=i;log['tout']+=o;m=a[a.find('['):a.rfind(']')+1];log['turns'].append(a)
            try:C=json.loads(m);assert all(isinstance(c,dict) for c in C)
            except Exception:P+=f'\n\n[AGENT]\n{a}\n\n[RESULTS]\ninvalid JSON list';continue
            P+=f'\n\n[AGENT]\n{m}'
            if not C:break
            if ph==0:G+=[c.get('table') for c in C if c.get('tool')=='get']
            P+='\n\n[RESULTS]\n'+'\n'.join(json.dumps(ex(D,c)) for c in C)
    res={o:dict(kind=knd[o],ok=int(D['order'][o]==O0['order'][o] and all(D[t][O0['order'][o][t]]==O0[t][O0['order'][o][t]] for t in TB[1:]))) for o in L};return log|dict(res=res,G=G)
def main(model,n):
    f=f'{H}/ep3_{model}.jsonl';D={(z['seed'],z['kind']) for z in map(json.loads,open(f))} if os.path.exists(f) else set();lk=threading.Lock()
    def one(j):
        if j in D:return
        try:z=episode(lambda s,p:X.cl(model,s,p),*j)
        except Exception as e:print('LỖI',model,j,str(e)[:200],flush=True);return
        with lk:open(f,'a').write(json.dumps(z|dict(seed=j[0],kind=j[1]))+'\n')
    with ThreadPoolExecutor(6) as e:list(e.map(one,[(s,c) for s in range(n) for c in('SACH','TRON','KHONG')]))
def an():
    from collections import Counter
    for m in('claude-haiku-5-5','claude-opus-5-5'):
        f=f'{H}/ep3_{m}.jsonl'
        if os.path.exists(f):
            Z=[json.loads(l) for l in open(f)]
            for c in('SACH','TRON','KHONG'):
                E=[z for z in Z if z['kind']==c]
                if E:print(m,c,'ca',len(E),'|',' | '.join(f"{k} {sum(x['ok'] for z in E for x in z['res'].values() if x['kind']==k)}/{2*len(E)}" for k in('D1','D2','D3')),'| bảng đọc phiên 1',dict(Counter(t for z in E for t in z['G'])),'| token',sum(z['tin']+z['tout'] for z in E)//len(E))
if __name__=='__main__':an() if sys.argv[1]=='an' else main(sys.argv[2],int(sys.argv[3]))
