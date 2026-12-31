"""X1 · tiêu chí ở CRITERIA.md. python3 cfgx.py A | B | an . Cache/file ra riêng, chỉ đọc kết quả sensitivity."""
import hashlib,json,os,re,sys,time,urllib.request,random
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../sensitivity',H+'/../arch_pilot',H+'/../parser_pilot']
import sens as Z
os.chdir(H);FAKE=os.environ.get('FAKE');C={}
OPT={'c0r':dict(temperature=0,presence_penalty=1.5),'c1r':dict(temperature=0,presence_penalty=0),'cP':dict(temperature=.7,presence_penalty=0,top_p=1.0,top_k=0)};SD={'c0r':[0],'c1r':[0],'cP':[1,2,3]}
if os.path.exists('cache.jsonl') and not FAKE:
    for l in open('cache.jsonl'):
        if l.endswith('\n'): k,v=json.loads(l);C[k]=v
def key(p,mx,o,rep): return hashlib.sha256(json.dumps([sorted(o.items()),rep,mx,p]).encode()).hexdigest()
def gen(p,mx,o,rep=0):
    k=key(p,mx,o,rep)
    if k not in C:
        if FAKE: return FAKE_GEN(p,mx,o,rep)
        b=json.dumps(dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(o,num_predict=mx,num_ctx=16384,stop=['<|im_end|>']))).encode()
        for n in range(4):
            try: r=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b),timeout=600));break
            except OSError as e:
                if n==3: raise
                print('THỬ LẠI',repr(e)[:90],flush=True);time.sleep(5*4**n)
        C[k]=[r['response'],r.get('prompt_eval_count'),r.get('eval_count'),r.get('done_reason')]
        with open('cache.jsonl','a') as g: g.write(json.dumps([k,C[k]])+'\n')
    return C[k][0]
FAKE_GEN=lambda *a:'Unknown'
def half(): I=Z.pick();return [i for s in('hqa','2wiki') for i in [x for x in I if x.startswith(s)][::2]]
def cells(): return [(i,c) for c in('cP','c0r','c1r') for i in (Z.pick() if c=='cP' else half())]
QS=lambda i:list(dict.fromkeys(r['q'] for r in Z.E[i]['A']['rounds']))
def A():
    for n,(i,c) in enumerate(cells()):
        K=Z.KS(i);t=time.time()
        for q in QS(i):
            for s in SD[c]:
                for k in K: gen(Z.sub_prompt(k,q),512,dict(OPT[c],seed=s),0)
        print('A',n,c,i,round(time.time()-t),'s',flush=True)
def episode(i,arm,pp,rep):
    import p8_closed as P8
    os.chdir(H);o=dict(temperature=0,presence_penalty=pp,seed=0);K=Z.KS(i);ix=P8.IX(Z.RAW[i]['context']);st=dict(seen=set());seq=Z.lead_prompt(Z.RAW[i]['input']);txt='';R=[];end='max_iter'
    for _ in range(16):
        x=gen(seq,2048,o,rep).rstrip();txt+=x;Q=Z.calls(x)
        if not Q:
            if Z.answer(x)!='No answer found': end='answered';break
            seq+=Z.after(x,Z.HINT,False);continue
        obs=[]
        for q in Q:
            if arm=='R5': F=P8.obsR5(ix,q,st)
            else: S=[gen(Z.sub_prompt(k,q),512,o,rep) for k in K];F={f'agent_{j}':d for j,t in enumerate(S) if not re.search('[uU]nknown',t) and (d:=Z.parse_sub(t))}
            R.append(dict(q=q,found=F));obs.append(json.dumps(F,indent=2,ensure_ascii=False) if F else 'No agents found relevant information for this query.')
        seq+=Z.after(x,'\n</tool_response>\n<tool_response>\n'.join(obs),True)
        if len(seq)>55000: end='context_full';break
    p=P8.tag(txt);g=Z.RAW[i]['answers'];return dict(id=i,arm=arm,pp=pp,rep=rep,pred=p,sub_em=int(p!='No answer found' and bool(Z.sub_em(p,g))),strict=int(p!='No answer found' and bool(Z.strict(p,g))),status=end,rounds=R,trace=txt)
CELLB=[('R5',1.5,1),('R5',0,1),('PA',1.5,2),('PA',0,2),('R5',1.5,2),('R5',0,2)]   # PA lần 1 lấy từ sensitivity/b.jsonl
def B():
    done={(x['id'],x['arm'],x['pp'],x['rep']) for x in map(json.loads,open('b.jsonl'))} if os.path.exists('b.jsonl') else set()
    for arm,pp,rep in CELLB:
        for i in Z.pick():
            if (i,arm,pp,rep) in done: continue
            e=episode(i,arm,pp,rep);print('B',arm,pp,rep,i,e['sub_em'],e['status'],flush=True)
            if not FAKE: open('b.jsonl','a').write(json.dumps(e,ensure_ascii=False)+'\n')
ws=lambda x:re.sub(r'\s+',' ',x).strip()
def frag(t): return [f for f in map(ws,re.split(r'\.\.\.|…|\\n|\n',re.sub(r'Paragraph \d+:','',str((Z.parse_sub(t) or {}).get('evidence') or '')))) if len(Z.z(f))>=8]
silent=lambda t:bool(re.match(r'\W*unknown',t,re.I)) or not frag(t)
def meas(per,K,gp):   # per: [seed][query][chunk] -> phản hồi
    o=[]
    for S in per:
        cov=set();loc=set();ok=n=ex=nf=si=tot=0
        for r in S:
            for j,t in enumerate(r):
                tot+=1
                if silent(t): si+=1;continue
                h=Z.cov(t,K[j],gp);cov|=h;loc|=Z.cov(t,K[j],gp,True);n+=1;ok+=bool(h);c=ws(K[j])
                for f in frag(t): nf+=1;ex+=f in c
        o.append((cov,ok/n if n else None,ex/nf if nf else None,si/tot,loc))
    a=lambda i:(lambda v:sum(v)/len(v) if v else None)([x[i] for x in o if x[i] is not None])
    return dict(phuloc=sum(len(x[4]) for x in o)/len(o)/len(gp),phu=sum(len(x[0]) for x in o)/len(o)/len(gp),du=sum(len(x[0])==len(gp) for x in o)/len(o),dung=a(1),nguyenvan=a(2),im=a(3),lap=len(set().union(*(x[0] for x in o)))/len(gp)-sum(len(x[0]) for x in o)/len(o)/len(gp))
def table():
    M={};T={'c0':(0,1.5),'c1':(0,0),'c2':(.7,0),'c3':(.7,1.5)}
    for i in Z.pick():
        K=Z.KS(i);gp=[g.strip() for g in Z.E[i]['gp']]
        for c,(t,p) in T.items():
            try: M[i,c]=meas([[[Z.gen_cached(Z.sub_prompt(k,q),512,t,p,s) for k in K] for q in QS(i)] for s in Z.SEEDS[c]],K,gp)
            except KeyError: pass
        for c in OPT:
            if c!='cP' and i not in half(): continue
            try: M[i,c]=meas([[[C[key(Z.sub_prompt(k,q),512,dict(OPT[c],seed=s),0)][0] for k in K] for q in QS(i)] for s in SD[c]],K,gp)
            except KeyError: pass
    return M
def eff(M,I,m):
    J=[i for i in I if all(M[i,c][m] is not None for c in('c0','c1','c2','c3'))];g=lambda i,c:M[i,c][m]
    return J,{'temperature':[((g(i,'c3')-g(i,'c0'))+(g(i,'c2')-g(i,'c1')))/2 for i in J],'penalty':[((g(i,'c0')-g(i,'c1'))+(g(i,'c3')-g(i,'c2')))/2 for i in J],'tương tác':[(g(i,'c3')-g(i,'c0'))-(g(i,'c2')-g(i,'c1')) for i in J]}
def kc(b): lo,hi=[float(x) for x in b[b.index('[')+1:b.index(']')].split(';')];return float(b.split()[0]),lo,hi
def dao(D):   # D: ô -> (điểm, cận dưới, cận trên) của BM25 − reader
    if any(v[1]>0 for v in D.values()) and any(v[2]<0 for v in D.values()): return 'xác nhận'
    return 'có thể' if min(v[0] for v in D.values())<0<max(v[0] for v in D.values()) else 'không thấy'
def phan(a,b): return a if a==b or 'xác nhận' not in(a,b) else f'hai chỉ số bất đồng (phu: {a}; phuloc: {b}) => không phán quyết'
def an():
    import p8_closed as P8
    os.chdir(H);M=table();I=Z.pick();full=all((i,c) in M for i in I for c in('c0','c1','c2','c3','cP')) and all((i,c) in M for i in half() for c in('c0r','c1r'));print('A','đủ mẫu' if full else 'THIẾU MẪU => KHÔNG PHÁN QUYẾT')
    if full:
        bm={}
        for i in I:
            ix=P8.IX(Z.RAW[i]['context']);st=dict(seen=set());b=set();gp=[g.strip() for g in Z.E[i]['gp']]
            for q in QS(i): b|={re.sub(r'^Paragraph \d+: ','',v['evidence']).strip() for v in P8.obsR5(ix,q,st).values()}
            bm[i]=len(b&set(gp))/len(gp)
        for m in('phu','phuloc','du','dung','nguyenvan','im','lap'):
            print('\n#',m,{c:round(100*sum(v)/len(v),1) for c in('c0','c1','c2','c3','cP') if (v:=[M[i,c][m] for i in I if M[i,c][m] is not None])})
            J,E=eff(M,I,m)
            for k,v in E.items():
                if m=='lap' and k!='penalty' : continue   # đọc lặp chỉ có nghĩa ở ô nhiều seed
                print('  ',k,len(J),'câu',Z.boot(v) if m!='lap' else 'c3−c2 '+Z.boot([M[i,'c3'][m]-M[i,'c2'][m] for i in I]))
            for a,b in(('c0r','c0'),('c1r','c1')):
                v=[M[i,a][m]-M[i,b][m] for i in half() if None not in(M[i,a][m],M[i,b][m])];v and print('   nhiễu nền',a,'−',b,Z.boot(v),'| trung bình |chênh| mỗi câu',round(100*sum(map(abs,v))/len(v),1))
            v=[M[i,'cP'][m]-M[i,'c2'][m] for i in I if None not in(M[i,'cP'][m],M[i,'c2'][m])];print('   cP − c2',Z.boot(v))
        for m in('phu','phuloc'): print('\nBM25 − reader theo cấu hình,',m,'(quyết định đảo hạng)' if m=='phu' else '(sau bộ lọc gốc, mô tả)',{c:Z.boot([bm[i]-M[i,c][m] for i in I]) for c in('c0','c1','c2','c3','cP')})
        H2={m:dao({c:kc(Z.boot([bm[i]-M[i,c][m] for i in I])) for c in('c0','c1','c2','c3','cP')}) for m in('phu','phuloc')};print('ĐẢO HẠNG:',phan(H2['phu'],H2['phuloc']),H2)
        v=[M[i,'c1']['phu']-M[i,'c0']['phu'] for i in I];z=lambda a,b:sum(M[i,a]['phu']-M[i,b]['phu'] for i in half())/len(half());nen=max(abs(z('c0r','c0')),abs(z('c1r','c1')));e=sum(v)/len(v);b=Z.boot(v);lo,hi=[float(x) for x in b[b.index('[')+1:-1].split(';')];print('\nTƯƠNG PHẢN CHÍNH phủ c1 − c0 (bỏ penalty, temperature 0)',b,'| nền lớn nhất',round(100*nen,1),'=>','CÓ hiệu ứng' if (lo>0 or hi<0) and abs(e)>nen else 'không phân biệt được với nhiễu (không chứng minh là bằng nhau)','| mọi tương phản khác: thăm dò')
    X=[json.loads(l) for l in open('b.jsonl')] if os.path.exists('b.jsonl') else [];Y={(x['id'],x['arm'],x['pp'],x['rep']):x['sub_em'] for x in X}
    if len(Y)!=len(X): raise ValueError('b.jsonl có khoá trùng')
    f=H+'/../sensitivity/b.jsonl'
    if os.path.exists(f):
        for x in map(json.loads,open(f)):
            if x['c'] in('c0','c1'): p=P8.tag(x['trace']);Y[x['id'],'PA',{'c0':1.5,'c1':0}[x['c']],1]=int(p!='No answer found' and bool(Z.sub_em(p,Z.RAW[x['id']]['answers'])))
    need=[(i,a,p,r) for i in I for a in('R5','PA') for p in(0,1.5) for r in(1,2)];mis=sum(k not in Y for k in need);print('\nB',f'thiếu {mis}/{len(need)}' if mis else 'đủ mẫu')
    if not mis:
        m=lambda i,a,p:(Y[i,a,p,1]+Y[i,a,p,2])/2
        for a in('R5','PA'):
            for p in(0,1.5): print('  ',a,'penalty',p,round(100*sum(m(i,a,p) for i in I)/len(I),1),'| câu đổi kết quả giữa hai lần y hệt',sum(Y[i,a,p,1]!=Y[i,a,p,2] for i in I),'/ 24')
        for p in(0,1.5): print('   PARSER − R5 ở penalty',p,Z.boot([m(i,'PA',p)-m(i,'R5',p) for i in I]))
        print('   phương pháp × penalty',Z.boot([m(i,'PA',0)-m(i,'R5',0)-m(i,'PA',1.5)+m(i,'R5',1.5) for i in I]))
if __name__=='__main__': {'A':A,'B':B,'an':an}[sys.argv[1]]()
