"""X2 · tiêu chí ở CRITERIA.md. python3 recov.py run | an"""
import itertools,hashlib,json,math,os,random,re,sys,time,urllib.request
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../p9',H+'/../arch_pilot',H+'/../parser_pilot']
import p9 as N9
os.chdir(H);FAKE=os.environ.get('FAKE');EM='qwen3-embedding:0.6b';C={};T=dict(index=0.0,nidx=0,query=0.0,nq=0,bm25=0.0,nbm=0,exp_goi=0,exp_token_vao=0,exp_token_ra=0,exp_giay=0.0);TIE=0
if os.path.exists('cache.jsonl') and not FAKE:
    for l in open('cache.jsonl'):
        if l.endswith('\n'): k,v=json.loads(l);C[k]=v
def post(path,d):
    for n in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434'+path,json.dumps(d).encode()),timeout=600))
        except OSError:
            if n==3: raise
            time.sleep(5*4**n)
def gen(p,mx):
    k=hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()
    if k not in C:
        if FAKE: return 'Unknown'
        t=time.time();r=post('/api/generate',dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(temperature=0,presence_penalty=0,seed=0,num_predict=mx,num_ctx=16384,stop=['<|im_end|>'])));C[k]=r['response']
        if mx==300: T['exp_goi']+=1;T['exp_token_vao']+=r.get('prompt_eval_count') or 0;T['exp_token_ra']+=r.get('eval_count') or 0;T['exp_giay']+=time.time()-t
        with open('cache.jsonl','a') as g: g.write(json.dumps([k,C[k]])+'\n')
    return C[k]
E_={}
INS='Instruct: Given a question, retrieve passages that help answer the question\nQuery:'
def emb(X,q=False):
    X=[INS+x if q else x for x in X];new=[x for x in dict.fromkeys(X) if x not in E_];t=time.time()
    for i in range(0,len(new),64):
        b=new[i:i+64];V=FAKE_EMB(b) if FAKE else post('/api/embed',dict(model=EM,input=b,truncate=False,keep_alive='10m'))['embeddings']
        if len(V)!=len(b) or len({len(v) for v in V})!=1 or any(not math.isfinite(a) for v in V for a in v) or any(not any(v) for v in V): raise ValueError('vector thiếu, lệch chiều, bằng 0 hoặc không hữu hạn')
        for x,v in zip(b,V): n=math.sqrt(sum(a*a for a in v)) or 1;E_[x]=[a/n for a in v]
    a,c=('query','nq') if q else('index','nidx');T[a]+=time.time()-t;T[c]+=len(new);return [E_[x] for x in X]
FAKE_EMB=lambda b:[[1.0,float(len(x)%7)] for x in b]
def order(S,duong=False):   # hoà điểm: thứ tự giả ngẫu nhiên cố định, không phụ thuộc vị trí hay đáp án
    h=lambda i:hashlib.md5(f'{TIE}|{i}'.encode()).hexdigest();return [i for i in sorted(range(len(S)),key=lambda i:(-S[i],h(i))) if not duong or S[i]>0]
def rrf(*L):
    o={}
    for S in L:
        for r,i in enumerate(S): o[i]=o.get(i,0)+1/(61+r)
    return sorted(o,key=lambda i:(-o[i],hashlib.md5(f'{TIE}|{i}'.encode()).hexdigest()))   # hoà: cùng khoá giả ngẫu nhiên như order
def inter(*L):
    o=[]
    for r in range(max(map(len,L))):
        for S in L:
            if r<len(S) and S[r] not in o: o.append(S[r])
    return o
ACT=('B','X','D','H','XD','CAS')
def ranks(q,e,P):   # mỗi hành động -> danh sách thứ hạng đầy đủ; điểm 0 của BM25 xếp cuối, hoà theo vị trí
    t=time.time();sb=N9.scores(q,P);T['bm25']+=time.time()-t;T['nbm']+=1;sx=N9.scores(q+' '+e,P);v=emb([q],True)[0];sd=[sum(a*b for a,b in zip(v,w)) for w in emb(P)];B,X,D=order(sb),order(sx),order(sd)
    s=sorted(sb,reverse=True);d=sorted(sd,reverse=True);qs=set(N9.nz(q));top=set(N9.nz(P[B[0]]))
    f=dict(gap=(s[0]-s[5])/s[0] if s[0] else 0,max=s[0]/max(1,len(qs)),phuq=len(qs&top)/max(1,len(qs)),dgap=d[0]-d[5],dmax=d[0],chung=len(set(B[:5])&set(D[:5]))/5,dai=len(qs)/10)
    b,x=order(sb,True),order(sx,True);return dict(B=B,X=X,D=D,H=rrf(b,D),XD=rrf(x,D),CAS=inter(b,x,D)),f   # đoạn BM25 điểm 0 không góp gì vào phép lai
EXPW='''A keyword search engine will look for passages in a collection of Wikipedia articles that help answer the query. The passage may use different words than the query.

Query: {q}

List 30 specific words or names that such a passage could contain. Output only the list, separated by commas.'''
def expand(q): return gen('<|im_start|>user\n'+EXPW.format(q=q)+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n',300)
strip=lambda p:re.sub(r'^Paragraph \d+: ','',p).strip()
def wiki():   # (câu, truy vấn, các đoạn, tập chỉ số vàng còn thiếu)
    import p8_closed as P8
    os.chdir(H);O=[]
    for e in map(json.loads,itertools.islice(open(H+'/../parser_pilot/e2.jsonl'),140)):   # không chạm 116 câu xác nhận của P8
        s,i=e['id'].split('-');r=next(x for x in json.load(open(f'{H}/../parser_pilot/data/{s}_100.json')) if str(x['index'])==i);P=[strip(b) for _,b in P8.IX(r['context']).fl];gp={g.strip() for g in e.get('gp') or []};g={j for j,p in enumerate(P) if p in gp}
        if not gp or len(g)<len(gp): continue
        O.append(dict(id=e['id'],q0=r['input'],Q=list(dict.fromkeys(x['q'] for x in e['A']['rounds'])),P=P,g=g))
    return O
def nap():   # p9.items() mở data/ theo đường dẫn tương đối
    try: os.chdir(N9.H);return N9.items()
    finally: os.chdir(H)
def run():
    out=[];I=nap();P9={x['id']:x for x in json.load(open(H+'/../p9/p9.json'))}
    W=wiki();ok=0
    for w in W: R,_=ranks(w['q0'],'',w['P']);ok+=bool(set(R['D'][:20])&w['g'])
    print('KIỂM DENSE: câu hỏi gốc có ≥1 đoạn vàng trong top-20',ok,'/',len(W),flush=True)
    if ok<.8*len(W): raise SystemExit('DENSE CÀI ĐẶT ĐÁNG NGỜ => DỪNG')
    for n,x in enumerate(I):
        e=P9[x['id']]['exp'];R,f=ranks(x['q'],e,x['P']);j=x['j'];z=dict(tap='nolima',id=x['id'],nhom=x['tpl'],vang=[j],hang={a:R[a] for a in('B','X','D')},f=f,r={a:R[a].index(j) for a in ACT},doc=P9[x['id']]['doc'],tra={})
        for a in('D','H','CAS'):
            o=gen(N9.sub_prompt('\n\n'.join(f'Paragraph {i+1}: {x["P"][i]}' for i in sorted(R[a][:20])),x['q']),512);d=None if re.match(r'\W*unknown',o,re.I) else N9.parse_sub(o);z['tra'][a]=bool(d and re.search(r'\b'+re.escape(x['ch'])+r'\b',str(d.get('answer')),re.I))
        out.append(z);n%20==0 and print('nolima',n,flush=True)
    for n,w in enumerate(W):
        have=set()
        for q in w['Q']:
            miss=w['g']-have
            if not miss: break
            e=expand(q);R,f=ranks(q,e,w['P']);out.append(dict(tap='wiki',id=w['id'],nhom=w['id'],q=q,vang=sorted(miss),hang={a:R[a] for a in('B','X','D')},f=f,r={a:min(R[a].index(j) for j in miss) for a in ACT}));have|=set(R['B'][:5])&w['g']
        n%20==0 and print('wiki',n,flush=True)
    json.dump(dict(rows=out,time=T),open('recov.json','w'),ensure_ascii=False)
def folds(X,k=5):
    G=sorted({x['nhom'] for x in X});random.Random(0).shuffle(G);return [set(G[i::k]) for i in range(min(k,len(G)))]
def logit(X,Y,it=300,lr=.5,l2=.05):
    w=[0]*(len(X[0])+1);n=len(X)
    for _ in range(it):
        g=[0]*len(w)
        for x,y in zip(X,Y):
            s=w[0]+sum(a*b for a,b in zip(w[1:],x));p=1/(1+math.exp(-max(-30,min(30,s))));d=p-y;g[0]+=d
            for i,a in enumerate(x): g[i+1]+=d*a
        w=[a-lr*(b/n+(l2*a if i else 0)) for i,(a,b) in enumerate(zip(w,g))]
    return w
def policy(X,k):   # trả về cho mỗi dòng: kết quả của hành động cố định và của chính sách, đều chọn ngoài mẫu
    fx={};po={};ch={}
    F=sorted(X[0]['f']);y=lambda x,a:int(x['r'][a]<k)
    for f in folds(X):
        tr=[x for x in X if x['nhom'] not in f];best=max(ACT,key=lambda a:(sum(y(x,a) for x in tr),-ACT.index(a)));mu={c:sum(x['f'][c] for x in tr)/len(tr) for c in F};sd={c:math.sqrt(sum((x['f'][c]-mu[c])**2 for x in tr)/len(tr)) or 1 for c in F};v=lambda x:[(x['f'][c]-mu[c])/sd[c] for c in F];Wt={a:logit([v(x) for x in tr],[y(x,a) for x in tr]) for a in ACT}
        for x in X:
            if x['nhom'] in f: s={a:Wt[a][0]+sum(p*q for p,q in zip(Wt[a][1:],v(x))) for a in ACT};c=max(ACT,key=lambda a:(s[a],a==best));fx[id(x)]=y(x,best);po[id(x)]=y(x,c);ch[id(x)]=c
    return [fx[id(x)] for x in X],[po[id(x)] for x in X],ch
def boot(X,v,n=4000):
    g={}
    for x,a in zip(X,v): g.setdefault(x['nhom'],[]).append(a)
    G=sorted(g);R=random.Random(0);b=sorted((lambda s:100*sum(s)/len(s))([a for t in R.choices(G,k=len(G)) for a in g[t]]) for _ in range(n));return 100*sum(v)/len(v),b[n//40],b[-n//40]
fm=lambda t:'%+.1f [%+.1f;%+.1f]'%t
def duda(X,k,n=2000):   # oracle − hành động cố định TỐT NHẤT TRÊN CHÍNH MẪU (thận trọng: không phồng do chọn baseline sai), bootstrap theo nhóm có chọn lại
    Y={a:[int(x['r'][a]<k) for x in X] for a in ACT};O=[max(Y[a][i] for a in ACT) for i in range(len(X))];g={}
    for i,x in enumerate(X): g.setdefault(x['nhom'],[]).append(i)
    f=lambda J:100*(sum(O[i] for i in J)-max(sum(Y[a][i] for i in J) for a in ACT))/len(J);G=sorted(g);R=random.Random(0);b=sorted(f([i for t in R.choices(G,k=len(G)) for i in g[t]]) for _ in range(n));return f(range(len(X))),b[n//40],b[-n//40]
def xet(h,g,ng,gc):   # nhãn từng mẫu; ng = số nhóm độc lập
    dat=gc>=10 and g[0]>=gc/3 and g[1]>0   # tử và mẫu cùng so với hành động cố định chọn ngoài mẫu
    if ng<30: return 'CHỈ SÀNG LỌC (ít nhóm): '+('dư địa nhỏ' if h[0]<=5 and h[2]<=10 else ('có dư địa và chính sách khai thác được => chỉ cho phép đo tiếp trên tập lớn hơn' if dat else 'có dư địa, chưa khai thác được') if h[0]>=10 else 'lưng chừng')
    if h[0]<=5 and h[2]<=10: return 'dư địa nhỏ'
    if h[0]>=10 and h[1]>0: return 'có dư địa, chính sách ngoài mẫu '+('ĐẠT' if dat else 'KHÔNG khai thác được (chỉ nói về logistic với tín hiệu này)')
    return 'chưa kết luận'
def lien(w,X):   # chuỗi truy vấn của câu phải là đúng đoạn đầu của w['Q'] và chỉ dừng khi đã đủ vàng hoặc hết truy vấn
    if [x['q'] for x in X]!=w['Q'][:len(X)] or not X: return False
    miss=set(w['g'])
    for x in X:
        if set(x['vang'])!=miss or not miss: return False
        miss-=set(x['hang']['B'][:5])
    return not miss or len(X)==len(w['Q'])
def du(R,I=None,W=None):   # đủ đúng tập đã định, không trùng, đủ sáu hành động; thiếu => không phán quyết
    I=I or {(x['id'],x['tpl']) for x in nap()};W=W or {w['id']:w for w in wiki() if w['Q']};k=[(x['tap'],x['id'],x.get('q')) for x in R]
    if len(set(k))!=len(k) or {(x['id'],x['nhom']) for x in R if x['tap']=='nolima'}!=I or {x['id'] for x in R if x['tap']=='wiki'}!=set(W) or any(not lien(W[i],[x for x in R if x['tap']=='wiki' and x['id']==i]) for i in W) or any(set(x['r'])!=set(ACT) or x['tap']=='wiki' and x['nhom']!=x['id'] for x in R): sys.exit('X2 thiếu, trùng hoặc lệch mẫu => không phán quyết')
def an(D=None):
    D=D or json.load(open('recov.json'));FAKE or du(D['rows']);FAKE or (lambda n:n==58 or sys.exit(f'NoLiMa thiếu mẫu {n}/58 => không phán quyết'))(sum(x['tap']=='nolima' for x in D['rows']));print('chi phí (giây, số lượt, token)',D['time']);K={}
    for tap in('nolima','wiki'):
        X0=[x for x in D['rows'] if x['tap']==tap]
        for ten,X in (('CHÍNH: mọi truy vấn',X0),('phụ, chọn bằng đáp án vàng nên không triển khai được: chỉ truy vấn BM25 top-5 hụt',[x for x in X0 if x['r']['B']>=5])):
            ng=len({x['nhom'] for x in X});print(f'\n## {tap} | {ten} | {len(X)} truy vấn, {ng} nhóm')
            if ng<5: print('quá ít nhóm, không tính');continue
            for k in(5,20):
                fx,po,ch=policy(X,k);h=duda(X,k);gc=100*sum(any(x['r'][a]<k for a in ACT)-b for x,b in zip(X,fx))/len(X);g=boot(X,[a-b for a,b in zip(po,fx)]);print(f'top-{k}',{a:round(100*sum(x['r'][a]<k for x in X)/len(X),1) for a in ACT},'| DƯ ĐỊA so cố định tốt nhất',fm(h),'| cố định chọn ngoài mẫu',round(100*sum(fx)/len(fx),1),'| chính sách − cố định (cùng ngoài mẫu)',fm(g))
                if k==20:
                    print('   =>',xet(h,g,ng,gc))
                    if X is X0: K[tap]=xet(h,g,ng,gc)
        if tap=='nolima':
            for a in('H','D','CAS'):
                v=[x['tra'][a]-.8*x['doc'] for x in X0];s={(m>1e-9)-(m<-1e-9) for t in {x['nhom'] for x in X0} for m in [(lambda z:sum(z)/len(z))([b for x,b in zip(X0,v) if x['nhom']!=t])]};print('   ','CHÍNH' if a=='H' else 'phụ','tra rồi đọc 1 lượt trên 20 đoạn của',a,fm(boot(X0,[x['tra'][a] for x in X0])),'| − 0,8·(reader biết đúng chunk)',fm(boot(X0,v)),'| dấu ổn định','có' if s in({1},{-1}) else 'KHÔNG')
    print('\nTỔNG HỢP (chỉ mẫu chính):',K,'=> dừng hướng chọn hành động tra cứu chỉ khi CẢ HAI tập đều dư địa nhỏ')
if __name__=='__main__': {'run':run,'an':an}[sys.argv[1]]()
