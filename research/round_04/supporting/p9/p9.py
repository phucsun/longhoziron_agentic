"""P9 · Khi tra từ khoá hụt hẳn (NoLiMa), có cần reader không, hay chỉ cần mở rộng truy vấn? Tiêu chí ở CRITERIA.md.
Mỗi câu × 1 vị trí kim (cố định theo seed). Kho = một cuốn truyện xáo trộn, đoạn 100 từ. Mọi lời gọi: temperature 0, presence_penalty 0.
 tra: BM25 câu hỏi gốc | mo: BM25 với câu hỏi + từ do mô hình gợi ý | doc: reader (prompt PARSER) trên chunk có kim | nhieu: reader trên 3 chunk ngẫu nhiên không kim
python3 p9.py run | an"""
import hashlib,json,math,os,random,re,string,sys,time,urllib.request
from collections import Counter
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../parser_pilot');os.chdir(H)
from run import sub_prompt,parse_sub
nz=lambda s:[w for w in re.sub('['+re.escape(string.punctuation)+']',' ',s.lower()).split() if w not in('a','an','the')]
KS=(5,20,50);CP=30   # 30 đoạn 100 từ ≈ 4096 token
C={}
if os.path.exists('cache.jsonl'):
    for l in open('cache.jsonl'):
        if l.endswith('\n'): k,v=json.loads(l);C[k]=v
def gen(p,mx):
    k=hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()
    if k not in C:
        b=json.dumps(dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(temperature=0,presence_penalty=0,seed=0,num_predict=mx,num_ctx=16384,stop=['<|im_end|>']))).encode()
        for n in range(4):
            try: r=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b),timeout=600));break
            except OSError:
                if n==3: raise
                time.sleep(5*4**n)
        C[k]=[r['response'],r.get('prompt_eval_count'),r.get('eval_count')]
        with open('cache.jsonl','a') as g: g.write(json.dumps([k,C[k]])+'\n')
    return C[k]
def items():
    B=[]
    for b in(1,2,3): w=open(f'data/b{b}.txt').read().split();B.append([' '.join(w[i:i+100]) for i in range(0,len(w),100)])
    O=[]
    for n in json.load(open('data/needle_set.json')):
        for tid,t in n['tests'].items():
            for hop,q in n['questions'].items():
                R=random.Random(f"{n['id']}|{tid}|{hop}");ch=R.choice(n['character_set']);a=t['input_args'];f=lambda s:re.sub(r'\{(\d)\}',lambda m:a[int(m[1])-1],s.replace('{CHAR}',ch))
                P=B[R.randrange(3)][:];j=R.randrange(len(P)-1);nd=f(n['needle']).split();w=P[j].split();L=len(w);c=R.randrange(max(1,L-len(nd)));P[j]=' '.join((w[:c]+nd+w[c:])[:L]);O.append(dict(id=f"{n['id']}-{tid}-{hop}",tpl=re.sub(r'\D','',n['id'])[:4],hop=hop,q=f(q),needle=f(n['needle']),ch=ch,P=P,j=j,rnd=R.sample([i for i in range(math.ceil(len(P)/CP)) if i!=j//CP],3)))
    return O
def scores(q,P):
    T=[Counter(nz(p)) for p in P];n=len(T);df=Counter(w for t in T for w in t);L=sum(sum(t.values()) for t in T)/n
    S=[sum(math.log(1+(n-df[w]+.5)/(df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/L)) for w in set(nz(q)) if t[w]) for t in T]
    return S
def pos(S,j): return 1+sum(s>=S[j] for i,s in enumerate(S) if i!=j)   # hoà điểm tính bất lợi cho tra cứu; điểm 0 vì thế xếp cuối
def rank(q,P,j): return pos(scores(q,P),j)
def rrf(A,B):
    o=[0]*len(A)
    for S in(A,B):
        for r,i in enumerate(sorted(range(len(S)),key=lambda i:(-S[i],i))): o[i]+=1/(60+r+1) if S[i]>0 else 0
    return o
EXP='''A keyword search engine will look for a passage in a long novel that answers the question. The passage does not use the question's own words. It may instead mention a related place, landmark, object, event, condition or profession that implies the answer.

Question: {q}

List 30 specific words or names that such a passage could contain. Output only the list, separated by commas.'''
def chunk(x,c): return '\n\n'.join(f'Paragraph {i+1}: {p}' for i,p in enumerate(x['P']) if i//CP==c)
def one(x):
    e=gen('<|im_start|>user\n'+EXP.format(q=x['q'])+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n',300)[0]
    D=lambda t:None if re.match(r'\W*unknown',t,re.I) else parse_sub(t);has=lambda t,k:bool((d:=D(t)) and re.search(r'\b'+re.escape(x['ch'])+r'\b',str(d.get(k)),re.I))
    A,B=scores(x['q'],x['P']),scores(e,x['P']);F=rrf(A,B);M=scores(x['q']+' '+e,x['P']);O=sorted(range(len(M)),key=lambda i:(-M[i],i))[:20];o20=gen(sub_prompt('\n\n'.join(f'Paragraph {i+1}: {x["P"][i]}' for i in sorted(O)),x['q']),512)[0];od=gen(sub_prompt(chunk(x,x['j']//CP),x['q']),512)[0];spk=lambda t:bool(not re.match(r'\W*unknown',t,re.I) and parse_sub(t))
    return dict(id=x['id'],tpl=x['tpl'],hop=x['hop'],r0=rank(x['q'],x['P'],x['j']),r1=rank(x['q']+' '+e,x['P'],x['j']),r2=pos(B,x['j']),r3=pos(F,x['j']),doc=has(od,'answer'),doc_trich=has(od,'evidence'),tra=has(o20,'answer'),nhieu=sum(spk(gen(sub_prompt(chunk(x,c),x['q']),512)[0]) for c in x['rnd'])/3,exp=e,n=len(x['P']))
def boot(X,f,n=4000):   # bootstrap theo KHUÔN kim: các câu cùng khuôn phụ thuộc nhau
    T=sorted({x['tpl'] for x in X});g={t:[f(x) for x in X if x['tpl']==t] for t in T};R=random.Random(0);v=[]
    for _ in range(n): s=[y for t in R.choices(T,k=len(T)) for y in g[t]];v.append(100*sum(s)/len(s))
    v.sort();a=[f(x) for x in X];return f'{100*sum(a)/len(a):.0f} [{v[n//40]:.0f};{v[-n//40]:.0f}]'
def an(X):
    print(len(X),'câu,',len({x['tpl'] for x in X}),'cặp khuôn kim | reader đọc đúng chunk có kim, nêu đúng nhân vật',boot(X,lambda x:x['doc']),'| reader nói ở chunk không kim',boot(X,lambda x:x['nhieu']))
    for k in KS: print(f'top-{k}: câu hỏi gốc',boot(X,lambda x:x['r0']<=k),'| mở rộng từ khoá',boot(X,lambda x:x['r1']<=k),'| chỉ từ mở rộng',boot(X,lambda x:x['r2']<=k),'| RRF',boot(X,lambda x:x['r3']<=k))
    m=lambda x:x['tra']-.8*x['doc'];s=lambda Y:sum(map(m,Y))/len(Y);T=sorted({x['tpl'] for x in X});print('TRẢ LỜI ĐÚNG: tra (câu hỏi + từ mở rộng) top-20 rồi 1 lượt đọc',boot(X,lambda x:x['tra']),'| đọc đúng chunk có kim',boot(X,lambda x:x['doc']),'(trích đúng',boot(X,lambda x:x['doc_trich'])+')','| tra − 0,8·đọc',boot(X,m),'| dấu ổn định khi bỏ từng cặp khuôn',(lambda g:g if g in({1},{-1}) else 'KHÔNG')({(v>1e-9)-(v<-1e-9) for t in T for v in [s([x for x in X if x['tpl']!=t])]}))
    for h in sorted({x['hop'] for x in X}): Y=[x for x in X if x['hop']==h];print(' ',h,len(Y),'reader',round(100*sum(x['doc'] for x in Y)/len(Y)),'mở rộng top-20',round(100*sum(x['r1']<=20 for x in Y)/len(Y)))
if __name__=='__main__':
    I=items()
    if sys.argv[1]=='run':
        X=[]
        for i,x in enumerate(I): X.append(one(x));i%10==0 and print(i,flush=True)
        json.dump(X,open('p9.json','w'),ensure_ascii=False,indent=1)
    else: X=json.load(open('p9.json'));assert len(X)==len(I)
    an(X)
