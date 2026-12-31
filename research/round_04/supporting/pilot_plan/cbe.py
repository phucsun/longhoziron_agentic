import json,random,re,sys,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
def call(u,n):
    d=dict(model='gemma3:4b',prompt=f'<start_of_turn>user\n{u}<end_of_turn>\n<start_of_turn>model\n',raw=True,stream=False,keep_alive='20m',options=dict(num_predict=n,temperature=0,seed=0,num_ctx=2048,stop=['<end_of_turn>']))
    for z in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=120))['response'].strip()
        except Exception: time.sleep(1+z)
    raise RuntimeError('ollama')
FN='Tom Mira Leo Anna Paul Nina Carl Rosa Hugo Elsa Ivan Clara Omar Lucy Finn Dora Karl Vera Noel Iris'.split()
LN='Marsh Keller Novak Ortiz Banner Quill Stroud Vance Doyle Frey Holt Lang Pruitt Sato Ward Yates Bloom Crane Dietz Esposito'.split()
CI='Oslo Lima Cairo Paris Quito Delhi Rome Tokyo Dublin Vienna Madrid Athens Prague Seoul Berlin Hanoi Lagos Boston Geneva Warsaw'.split()
F='Zentra Kolvex Brimar Dulcor Fenwix Astrel'.split()
def inst(s):
    r=random.Random(s); n=[a+' '+b for a,b in zip(r.sample(FN,14),r.sample(LN,14))]; c=r.sample(CI,4); f=r.sample(F,4)
    P=[[f'{n[2*i+1]} was born in {c[i]}.' for i in range(4)],[f'{n[2*i]} is married to {n[2*i+1]}.' for i in range(4)],[f'{f[i]} was founded by {n[2*i]}.' for i in range(4)]]
    for k in range(3):
        P[k]+=[f'{n[8+2*k]} works with {n[9+2*k]}.',f'{n[r.randrange(8)]} works with {n[8+2*k]}.']; r.shuffle(P[k])
    j=r.randrange(4); P=[' '.join(p) for p in P]
    return dict(seed=s,q=f'In which city was the spouse of the founder of {f[j]} born?',a=c[j],linkable=P,unlinkable=[P[0],P[2],P[1]])
def schema(q): return 'firm|founded by|person\nperson|married to|person\nperson|born in|city'
def parse(o):
    E=[]
    for l in o.splitlines():
        p=[x.strip(' .-*') for x in l.split('|')]
        if len(p)==3 and all(p): E.append(tuple(p))
    return E
REL=('born in','married to','founded by')
def extract(sc,c):
    E=[]
    for t in re.split(r'(?<=\.) ',c):
        E+=[e for e in parse(call(f'Convert the sentence to subject|relation|object. Allowed relations: born in, married to, founded by. If the sentence states another relation, output NONE.\nAnn Poe was born in Turin. -> Ann Poe|born in|Turin\nSam Lee works with Ann Poe. -> NONE\nJoe Kim is married to Sue Orr. -> Joe Kim|married to|Sue Orr\nAcme was founded by Joe Kim. -> Acme|founded by|Joe Kim\n{t} ->',30)) if e[1] in REL]
    return E
S=lambda E:'\n'.join('|'.join(e) for e in E)
inv=lambda r:' > '.join(p[1:] if p[0]=='~' else '~'+p for p in reversed(r.split(' > ')))
def comp(E,seed):                                   # connected component containing edge `seed`
    c={seed}; g=True
    while g:
        n={x for e in c for x in (e[0],e[2])}; d={e for e in E if e[0] in n or e[2] in n}; g=d!=c; c=d
    return c
def fit(E,q,B,con,chain=True):
    E=list(dict.fromkeys(E))
    while con and len(S(E))>B:
        hit=None
        for x in E:                                   # oldest first
            for v in (x[0],x[2]):
                inc=[e for e in E if v in (e[0],e[2])]
                if v not in q and len(inc)==2: hit=(v,inc); break
            if hit: break
        if not hit: break
        v,(a,b)=hit
        if a[2]!=v and b[2]==v: a,b=b,a               # keep natural directions when possible
        if a[2]!=v: a=(a[2],inv(a[1]),a[0])
        if b[0]!=v: b=(b[2],inv(b[1]),b[0])
        k=min(E.index(e) for e in hit[1]); E=[e for e in E if e not in hit[1]]
        if a[0]!=b[2]: E.insert(k,(a[0],a[1]+' > '+b[1],b[2]))
    while len(S(E))>B:
        if chain:                                   # drop a whole candidate chain, never the one tied to the question
            f=next((c for e in E for c in [comp(E,e)] if not any(x in q for d in c for x in (d[0],d[2]))),None)
            if f: E=[e for e in E if e not in f]; continue
        k=next((i for i,e in enumerate(E) if e[0] not in q and e[2] not in q),0); E.pop(k)
    return E
AC={}
def answer(q,m):
    if (q,m) not in AC:
        AC[q,m]=call(f'Notes, one per line as subject|relation|object. "A|r1 > r2|B" means: follow r1 from A, then r2, and you reach B. "~r" means r read backwards.\n{m or "(empty)"}\nQuestion: {q}\nTrace the notes step by step in at most 30 words, then write the final line "Answer: <city>".',90)
    o=AC[q,m]; return o.split('Answer:')[-1].strip() if 'Answer:' in o else ''
KEEP='Relevant names may only be identified by later parts, so keep all candidate facts. '
MERGE='When two facts share a middle person, merge them into one fact about the endpoints and drop the middle person, to save space. '
SC={}
def rewrite(q,m,c,B,x): return call(f'You read a text in parts and keep a short memory.\nQuestion: {q}\nRelevant relation types:\n{SC[q]}\nCurrent memory:\n{m or "(empty)"}\nNew part: {c}\n{KEEP}{x}Rewrite the memory in at most {B} characters, one fact per line as subject|relation|object. Output only the new memory.',B//2)[:B]
def one(s):
    x=inst(s);q=x['q'];SC[q]=schema(q);out=dict(seed=s,a=x['a'],schema=SC[q],q=q);cache={c:extract(SC[q],c) for c in x['linkable']};out['ext']=[cache[c] for c in x['linkable']]
    for o in ('linkable','unlinkable'):
        for B in (120,180,400):
            for name,con,ch in (('contract',1,True),('nocontract',0,True),('nocontract_fifo',0,False)):
                E=[]
                for c in x[o]: E=fit(E+cache[c],q,B,con,ch)
                m=S(E); out[f'{o}|{B}|{name}']=(m,answer(q,m))
        B=180
        for name,p in (('rewrite',''),('mergeprompt',MERGE)):
            m=''
            for c in x[o]: m=rewrite(q,m,S(cache[c]),B,p)
            out[f'{o}|{B}|{name}']=(m,answer(q,m))
        H=['','']
        for t,c in enumerate(x[o]): H[t%2]=rewrite(q,H[t%2],S(cache[c]),B//2,'')
        m='\n'.join(H); out[f'{o}|{B}|mhm']=(m,answer(q,m))
    return out
if __name__=='__main__':
    a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; t=time.time()
    with ThreadPoolExecutor(2) as ex, open(f,'w') as g:
        for r in ex.map(one,range(a,b)): g.write(json.dumps(r)+'\n'); g.flush(); print(r['seed'],round(time.time()-t),flush=True)
