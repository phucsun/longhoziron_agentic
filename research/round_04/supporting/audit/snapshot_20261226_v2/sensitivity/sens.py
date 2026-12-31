"""Độ nhạy của quan sát E2 với cấu hình sinh. Độc lập với E2 (cache, file ra riêng). Tiêu chí ở CRITERIA.md.
Cấu hình (reader / lead):  c0 = E2: T0, pp1.5 | c1 = T0, pp0 | c2 = giống bài gốc: reader T0.7 pp0, lead T0 pp0 | c3 = reader T0.7 pp1.5, lead như E2
python3 sens.py A   : CÙNG (truy vấn, chunk) của trace E2, chỉ hỏi lại reader
python3 sens.py B   : chạy khép kín
python3 sens.py an  : phân tích (chỉ CPU)"""
import hashlib,json,math,os,random,re,sys,time,urllib.request
from collections import Counter
H=os.path.dirname(os.path.abspath(__file__));PP=H+'/../parser_pilot';AP=H+'/../arch_pilot';FAKE=os.environ.get('FAKE');sys.path[:0]=[PP,AP];os.chdir(H)
from run import norm,strict,sub_em,answer,parse_sub,sub_prompt,lead_prompt,after,chunks,calls,HINT
CFG={'c0':((0,1.5),(0,1.5)),'c1':((0,0),(0,0)),'c2':((.7,0),(0,0)),'c3':((.7,1.5),(0,1.5))};SEEDS={'c0':[0],'c1':[0],'c2':[1,2,3],'c3':[1,2,3]}
OUT='/dev/null' if FAKE else 'cache.jsonl';C={}
if os.path.exists('cache.jsonl') and not FAKE:
    for l in open('cache.jsonl'):
        if l.endswith('\n'): k,v=json.loads(l);C[k]=v
def gen(p,mx,T,pp,seed):
    k=hashlib.sha256(f'{T}|{pp}|{seed}|{mx}|{p}'.encode()).hexdigest()
    if k not in C:
        if FAKE: return FAKE_GEN(p,mx,T,pp,seed)
        b=json.dumps(dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(temperature=T,presence_penalty=pp,seed=seed,num_predict=mx,num_ctx=16384,stop=['<|im_end|>']))).encode()
        for n in range(4):
            try: r=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b),timeout=600));break
            except OSError as e:
                if n==3: raise
                print('THỬ LẠI',repr(e)[:90],flush=True);time.sleep(5*4**n)
        C[k]=[r['response'],r.get('prompt_eval_count'),r.get('eval_count'),r.get('done_reason')]
        with open(OUT,'a') as g: g.write(json.dumps([k,C[k]])+'\n')
    return C[k][0]
FAKE_GEN=lambda *a:'Unknown'
E={e['id']:e for e in map(json.loads,open(PP+'/e2.jsonl'))};RAW={f"{s}-{r['index']}":r for s in('hqa','2wiki') for r in json.load(open(f'{PP}/data/{s}_100.json'))}
def pick(n=12):   # 12 câu mỗi tập, ngẫu nhiên, trong 140 câu đầu (không chạm tập xác nhận P8)
    I=list(E)[:140];R=random.Random(2027);return sorted(x for s in('hqa','2wiki') for x in R.sample([i for i in I if i.startswith(s)],n))
def KS(i): return chunks(RAW[i]['context'],lambda s:len(s)/3.75,4096)
def A():
    for n,i in enumerate(pick()):
        K=KS(i);t=time.time()
        for q in dict.fromkeys(r['q'] for r in E[i]['A']['rounds']):
            for c in('c0','c1','c2','c3'):
                (T,pp),_=CFG[c]
                for s in SEEDS[c]:
                    for k in K: gen(sub_prompt(k,q),512,T,pp,s)
        print('A',n,i,round(time.time()-t),'s',flush=True)
def episode(i,c,s):   # như B1 (chỉ loại khi cả phản hồi là Unknown) và như A gốc: chạy bằng bộ lọc GỐC của PARSER để so với E2-A
    (T,pp),(T2,pp2)=CFG[c];K=KS(i);seq=lead_prompt(RAW[i]['input']);R=[];txt='';st='max_iter'
    for _ in range(16):
        o=gen(seq,2048,T2,pp2,0).rstrip();txt+=o;Q=calls(o)
        if not Q:
            if answer(o)!='No answer found': st='answered';break
            seq+=after(o,HINT,False);continue
        obs=[]
        for q in Q:
            S=[gen(sub_prompt(k,q),512,T,pp,s) for k in K];F={f'agent_{j}':d for j,t in enumerate(S) if not re.search('[uU]nknown',t) and (d:=parse_sub(t))}
            R.append(dict(q=q,raw=S));obs.append(json.dumps(F,indent=2,ensure_ascii=False) if F else 'No agents found relevant information for this query.')
        seq+=after(o,'\n</tool_response>\n<tool_response>\n'.join(obs),True)
        if len(seq)>55000: st='context_full';break
    g=RAW[i]['answers'];p=answer(txt);return dict(id=i,c=c,seed=s,pred=p,sub_em=int(p!='No answer found' and sub_em(p,g)),strict=int(strict(p,g)),status=st,rounds=R,trace=txt)
def B():
    f='b.jsonl';done={(x['id'],x['c'],x['seed']) for x in map(json.loads,open(f))} if os.path.exists(f) else set()
    for c in('c0','c1','c2'):
        for s in SEEDS[c]:
            for i in pick():
                if (i,c,s) in done: continue
                e=episode(i,c,s);print('B',c,s,i,e['sub_em'],e['status'],len(e['rounds']),flush=True)
                if not FAKE: open(f,'a').write(json.dumps(e,ensure_ascii=False)+'\n')
z=lambda x:re.sub(r'\W','',x.lower())
def cov(t,k,gp,goc=False):   # goc: chỉ tính thứ lọt qua bộ lọc gốc của PARSER (thứ lead thật sự nhận)
      # đoạn vàng trong chunk k mà câu trích nằm nguyên văn (bỏ dấu cách, dấu câu)
    if re.match(r'\W*unknown',t,re.I) or goc and re.search('[uU]nknown',t): return set()
    ev=str((parse_sub(t) or {}).get('evidence') or '');fr=[z(f) for f in re.split(r'\.\.\.|…|\\n|\n',re.sub(r'Paragraph \d+:','',ev))]
    return {g for g in gp if g in k and any(len(f)>=8 and f in z(g) for f in fr)}
def sil(t): return bool(re.fullmatch(r'\W*unknown\W*',t.strip(),re.I))
def boot(v,n=4000): R=random.Random(0);b=sorted(sum(R.choices(v,k=len(v)))/len(v) for _ in range(n));return f'{100*sum(v)/len(v):+.1f} [{100*b[n//40]:+.1f};{100*b[-n//40]:+.1f}]'
def an():
    import p8_closed as P8
    I=pick();M={};bm={}
    for i in I:
        K=KS(i);gp=[g.strip() for g in E[i]['gp']];Q=list(dict.fromkeys(r['q'] for r in E[i]['A']['rounds']));old={(r['q'],j):t for r in E[i]['A']['rounds'] for j,t in enumerate(r['raw'])};ix=P8.IX(RAW[i]['context']);st=dict(seen=set());b=set()
        for q in Q: b|={re.sub(r'^Paragraph \d+: ','',v['evidence']).strip() for v in P8.obsR5(ix,q,st).values()}
        bm[i]=len(b&set(gp))/len(gp)
        for c in CFG:
            (T,pp),_=CFG[c];per=[]
            for s in SEEDS[c]:
                try: per.append([[gen_cached(sub_prompt(k,q),512,T,pp,s) for k in K] for q in Q])
                except KeyError: per=None;break
            if per is None: continue
            sets=[set().union(*(cov(t,K[j],gp) for r in S for j,t in enumerate(r))) for S in per];ng=[len(set().union(*(cov(t,K[j],gp,True) for r in S for j,t in enumerate(r))))/len(gp) for S in per];fl=[t for S in per for r in S for t in r]
            pairs=[(a,q) for a in range(len(K)) for q in range(len(Q))];dis=[len({z(S[q][a]) for S in per}) for a,q in pairs];mix=[len({sil(S[q][a]) for S in per})>1 for a,q in pairs]
            evs=[[(j,v) for r in S for j,t in enumerate(r) if (v:=z(str((parse_sub(t) or {}).get('evidence') or '')))] for S in per]
            M[i,c]=dict(cov=sum(len(x) for x in sets)/len(sets)/len(gp),uni=len(set().union(*sets))/len(gp),sil=sum(map(sil,fl))/len(fl),part=sum('nknown' in t and bool((parse_sub(t) or {}).get('evidence')) for t in fl)/len(fl),ng=sum(ng)/len(ng),dup=sum(1-len(set(o))/len(o) if o else 0 for o in evs)/len(evs),dis=sum(dis)/len(dis),mix=sum(mix)/len(mix),same=sum(old[q,j]==per[0][n][j] for n,q in enumerate(Q) for j in range(len(K)))/len(Q)/len(K))
    J=[i for i in I if all((i,c) in M for c in CFG)];print('PHẦN A',len(J),'/ 24 câu đủ mọi cấu hình | BM25 top-5',round(100*sum(bm[i] for i in J)/max(1,len(J)),1))
    if J:
        for c in CFG: a=lambda k:100*sum(M[i,c][k] for i in J)/len(J);print(f"{c}: phủ vàng {a('cov'):.1f} (sau lọc gốc {a('ng'):.1f}) | gộp mọi seed {a('uni'):.1f} | im lặng {a('sil'):.1f}% | có câu trích + Unknown {a('part'):.1f}% | trích lặp {a('dup'):.0f}% | số phản hồi khác nhau/3 seed {a('dis')/100:.2f} | lúc im lúc nói {a('mix'):.1f}% | trùng hệt E2 {a('same'):.0f}%")
        d=lambda a,b,k='cov',k2=None:boot([M[i,a][k2 or k]-M[i,b][k] for i in J])
        if len(J)<24: print('THIẾU MẪU => KHÔNG ĐƯỢC PHÁN QUYẾT; số dưới chỉ để theo dõi')
        print('S1 phủ c2−c0',d('c2','c0'),'| temperature c2−c1',d('c2','c1'),'| penalty c1−c0',d('c1','c0'),'| im lặng c2−c0',d('c2','c0','sil'),'| sau lọc gốc c2−c0',d('c2','c0','ng'));print('S2 đọc lặp 3 seed (c2 gộp − c2 một lượt)',d('c2','c2','cov','uni'));print('S3 BM25 − reader c2',boot([bm[i]-M[i,'c2']['cov'] for i in J]),'| BM25 − reader c2 gộp',boot([bm[i]-M[i,'c2']['uni'] for i in J]))
    X=[json.loads(l) for l in open('b.jsonl')] if os.path.exists('b.jsonl') else [];Y={(x['id'],x['c'],x['seed']):x for x in X}
    if len(Y)!=len(X): raise ValueError('b.jsonl có khoá trùng')
    print('PHẦN B',Counter((x['c'],x['seed']) for x in X))
    if X:
        full=[i for i in I if all((i,c,s) in Y for c in('c0','c1','c2') for s in SEEDS[c])];f0=[i for i in I if (i,'c0',0) in Y]
        print('S4 chạy lại mới c0 so E2: trace giống hệt',sum(Y[i,'c0',0]['trace']==E[i]['A']['trace'] for i in f0),'/',len(f0),'| cùng đúng/sai',sum(Y[i,'c0',0]['sub_em']==int(answer(E[i]['A']['trace'])!='No answer found' and sub_em(answer(E[i]['A']['trace']),RAW[i]['answers'])) for i in f0))
        if len(full)<24: print('THIẾU MẪU => KHÔNG ĐƯỢC PHÁN QUYẾT')
        for c in('c0','c1','c2'): print(c,len(full),'câu',{k:[round(100*sum(Y[i,c,s][k] for i in full)/max(1,len(full)),1) for s in SEEDS[c]] for k in('sub_em','strict')},'| truy vấn/câu',round(sum(len(Y[i,c,s]['rounds']) for i in full for s in SEEDS[c])/max(1,len(full))/len(SEEDS[c]),1))
        if full: m=lambda i,c,k:sum(Y[i,c,s][k] for s in SEEDS[c])/len(SEEDS[c]);print('S5 Sub_EM c2−c0',boot([m(i,'c2','sub_em')-m(i,'c0','sub_em') for i in full]),'| c1−c0',boot([m(i,'c1','sub_em')-m(i,'c0','sub_em') for i in full]),'| câu đổi đúng/sai giữa 3 seed c2',sum(len({Y[i,'c2',s]['sub_em'] for s in SEEDS['c2']})>1 for i in full))
def gen_cached(p,mx,T,pp,s): return C[hashlib.sha256(f'{T}|{pp}|{s}|{mx}|{p}'.encode()).hexdigest()][0]
if __name__=='__main__': {'A':A,'B':B,'an':an}[sys.argv[1]]()
