"""ORD-1. python3 ord1.py BACKEND m1,m2 SỐ_CÂU [nhánh,...]"""
import sys,json,random,re,os,hashlib,threading;import joinlib as J_;import run_strong as R
from concurrent.futures import ThreadPoolExecutor
R.SYS="You are a helpful assistant.";MRP=json.load(open('mr_prompts.json'));CAP=400;R.NP=3000
A='Bal Cor Dun Fen Gar Hal Jor Kel Lum Mor Nar Pel Quil Ros Sel Tor Ul Ver Wex Yar Zan Bren Cald Drom'.split();B_='mere wick ford stead holm by ton dale rath mouth leigh gate'.split();F_='Ines Mirela Greta Nadia Pavel Tomas Ivo Desmond Rosa Hugh Oskar Lena Petra Amos Edwin Joan Calla Jonas Merle Sylvie Ada Rolf Hector Imani'.split();W1='Copper Silent Paper Winter Velvet Glass Hollow Amber Crooked Distant Broken Scarlet'.split();W2='Lantern Orchard Harbour Ledger Quarry Meridian Compass Sparrow Kingdom Letter Garden Window'.split()
FILL=['The regional archive reopened after a two-year restoration.','A small fair is held in the square every autumn.','Local records from that decade are incomplete.','The road north was resurfaced last spring.','Several visitors remarked on the unusual weather.','The committee postponed its decision until the next session.']
def item(seed,m):
    r=random.Random(seed*1000+m);T=r.sample([f'The {a} {b}' for a in W1 for b in W2],m);P=r.sample([f'{f} {a}{b}' for f in F_ for a in A for b in B_[:4]],m);C=r.sample([a+b for a in A for b in B_[4:]],m);V=r.sample([f'River {a}{b}' for a in A for b in ('en','ish','ow','el','ara')],m)
    pc=r.sample(range(m),m);cv=r.sample(range(m),m);S1=[f'{T[i]} was written by {P[i]}.' for i in range(m)];S2=[f'{P[i]} was born in {C[pc[i]]}.' for i in range(m)];S3=[f'The {V[cv[i]]} flows through {C[i]}.' for i in range(m)]
    for s in(S1,S2,S3):r.shuffle(s)
    F=lambda s:' '.join(x for i,y in enumerate(s) for x in([y]+([r.choice(FILL)] if i%3==0 else [])))
    X=[F(S1),F(S2),F(S3),' '.join(r.sample(FILL,4))]
    return dict(q=f'Which river flows through the birthplace of the author of {T[0]}?',gold=V[cv[pc[0]]],fwd=X,rev=[X[2],X[1],X[0],X[3]])
P_CONST=lambda q:re.findall(r'(?:The )?[A-Z][a-z]+ [A-Z][a-z]+',q)   # tên riêng trong câu hỏi gốc, không lấy từ kế hoạch
def main(BK,ms,n,arms):
    f0={'claude':R.claude,'codex':R.codex}.get(BK) or R.local(BK);out=f"ord1_{BK.replace(':','_')}{'_MR' if arms[0][:2]=='MR' else ''}.jsonl";C={(z:=json.loads(l))['key']:z for l in open(out)} if os.path.exists(out) else {};g=open(out,'a');LK={};ML=threading.Lock()
    def f(p):
        k=hashlib.md5(p.encode()).hexdigest()
        with ML:lk=LK.setdefault(k,threading.Lock())
        with lk:   # một khoá cho mỗi lời nhắc: không gọi trùng khi chạy đa luồng
            if k not in C:
                y=f0(p)|dict(key=k,prompt=p)
                with ML:C[k]=y;g.write(json.dumps(y,ensure_ascii=False)+'\n');g.flush()
        return C[k]
    nm=lambda s:' '.join(re.sub(r'[^a-z0-9]',' ',str(s).lower()).split())
    def coa(q,X,keep,lim=1):
        cu='';U=0;L=0
        for c in X:
            y=f(f"{c}\nHere is the summary of the previous source text: {cu}\nQuestion: {q}\nYou need to read current source text and summary of previous source text (if any) and generate a summary to include them both. Later, this summary will be used for other agents to answer the Query, if any. So please write the summary that can include the evidence for answering the Query:"+(' Keep every fact that could match any step of the Query, even if you cannot yet tell which one is needed.' if keep else '')+(f'\n(The summary must not exceed {CAP*3//4} words.)' if lim else ''));cu=y['text'] if not lim else ' '.join(y['text'].split()[:CAP*3//4]);U+=(y['tin'] or 0)+(y['tout'] or 0);L=max(L,y['tout'] or 0)
        y=f(f"Answer with the shortest possible answer.\nThe following are given passages. However, the source text is too long and has been summarized. You need to answer based on the summary:\n{cu}\nQuestion: {q}\nAnswer:");return y['text'],U+(y['tin'] or 0)+(y['tout'] or 0),L,nm(cu)
    def mr(q,X,drop=1):   # LLMxMapReduce (ACL 2025) V1, lời nhắc nguyên văn từ mã; bỏ collapse vì đầu ra map ngắn hơn cửa sổ
        M=[f(MRP['map_prompt'].replace('{context}',c).replace('{question}',q)) for c in X];U=sum((y['tin'] or 0)+(y['tout'] or 0) for y in M);keep=[y['text'] for y in M if not drop or '[NO INFORMATION]' not in y['text'].upper()]
        if not keep:return '[NO INFORMATION]',U,max(y['tout'] or 0 for y in M),''
        y=f(MRP['reduce_prompt'].replace('{context}','\n'.join(f'Information of Chunk {i}:\n{t}\n' for i,t in enumerate(keep))).replace('{question}',q));a=re.split(r'Answer:\**',y['text'])[-1].strip();return a,U+(y['tin'] or 0)+(y['tout'] or 0),max(z['tout'] or 0 for z in M),nm(' '.join(keep))
    def rel(q,X):
        y=f(R.p_plan(dict(q=q)));P=[str(s) for s in(R.js(y['text'],'[') or [])];U=(y['tin'] or 0)+(y['tout'] or 0);K=[];L=0
        st='\n'.join(f'{i}. {re.sub(r"#(\d+)",lambda m:"[any]",s)}' for i,s in enumerate(P,1))
        for c in X:   # worker độc lập, không nhận gì từ worker khác
            y=f(f"Text:\n{c}\n\nRelations to look for, where [any] stands for any entity:\n{st}\n\nList every fact in the text that states one of these relations, for whatever entity it is about. One per line: relation number | entity the fact is about | value. Write NONE if there is none.");U+=(y['tin'] or 0)+(y['tout'] or 0);L=max(L,y['tout'] or 0)
            for t in J_.parse(y['text'],len(P)):K.append(t)
        cm=max(P_CONST(q),key=len,default=q);plan=[dict(refs=[int(x) for x in re.findall(r'#(\d+)',s)],const=cm) for s in P];a=J_.answers(plan,K);return a[0] if len(a)==1 else 'NHIỀU HOẶC KHÔNG: '+str(a),U,L,''
    def one(j):
        m,s,o,a=j;x=item(s,m);X=x[o]
        if a=='FULL':y=f('\n'.join(X)+f"\n\nQuestion: {x['q']}\nAnswer with the shortest possible answer.\nAnswer:");r=y['text'],(y['tin'] or 0)+(y['tout'] or 0),0,''
        else:r=rel(x['q'],X) if a=='REL' else mr(x['q'],X,a=='MR') if a in('MR','MRK') else coa(x['q'],X,a!='COA',a!='KEEPX')
        g_=nm(x['gold']).replace('river ','');RIV={nm(z).replace('river ','') for z in re.findall(r'River \w+',' '.join(X))};return dict(m=m,s=s,o=o,a=a,ok=int(g_ in nm(r[0]).split() and len({w for w in nm(r[0]).split() if w in RIV})==1),kept=int(g_ in r[3]),use=r[1],mx=r[2],pred=r[0][:120],gold=x['gold'])
    J=[(m,s,o,a) for m in ms for s in range(n) for o in('fwd','rev') for a in arms]
    with ThreadPoolExecutor(4 if BK in('claude','codex') else 1) as ex:Z=list(ex.map(one,J))
    json.dump(Z,open(f"ord1_{BK.replace(':','_')}_{'-'.join(map(str,ms))}{'' if len(arms)>3 else '_'+'-'.join(arms)}.json",'w'),ensure_ascii=False,indent=1)
    for m in ms:
        for a in arms:
            r={o:[z for z in Z if z['m']==m and z['a']==a and z['o']==o] for o in('fwd','rev')};t=lambda k,o:sum(z[k] for z in r[o]);print(BK,'m',m,a,'| đúng xuôi',t('ok','fwd'),'ngược',t('ok','rev'),'/',n,'| sông đúng còn trong tóm tắt cuối',t('kept','fwd'),t('kept','rev'),'| token/câu',t('use','fwd')//n,t('use','rev')//n,'| tin dài nhất',max(z['mx'] for z in r['fwd']+r['rev']),flush=True)
if __name__=='__main__':main(sys.argv[1],[int(x) for x in sys.argv[2].split(',')],int(sys.argv[3]),(sys.argv[4] if len(sys.argv)>4 else 'COA,KEEP,KEEPX,REL,FULL').split(','))
