"""FUT-1. python3 future/fut1.py MODEL N   (tiêu chí: CRITERIA_FUT1.md)"""
import sys,json,re,os,hashlib,threading,subprocess,tempfile,random,math
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));RANK=['audit','inspection','memo']   # cao -> thấp
RULE="When reports about the same question disagree, trust the highest-ranked report that has not been withdrawn. Rank: audit > inspection > memo."
def world(w):
    r=random.Random(f'fut{w}');A='ba ce di fo gu ha je ki lo mu na pe qui ro sa te vu wi xo ye za'.split();used=set()
    def nm(k=3):
        while 1:
            s=''.join(r.choice(A) for _ in range(k)).capitalize()
            if s not in used:used.add(s);return s
    ids=r.sample(range(100,1000),60);F=[]
    def rep(rank,h,u,v,tag):
        i=f'R{ids.pop()}';F.append(dict(id=i,rank=rank,h=h,u=u,v=v,tag=tag,s=f"[{i}] {rank.capitalize()} report {i}: "+[f"project {u} is led by {v}.",f"{v} is the depot assigned to {u}.",f"depot {u} ships through the port of {v}."][h]));return i
    def chain(t):
        X=nm();p1,p2,d1,d2,d3=(nm() for _ in range(5));q=[nm() for _ in range(4)]
        a1=rep('audit',0,X,p1,t+'a1');rep('audit',0,X,p1,t+'a1b') if 0 else None
        rep('memo',0,X,p2,t+'alt1');rep('audit',1,p1,d1,t+'a2');rep('memo',1,p1,d2,t+'alt2');rep('inspection',1,p2,d3,t+'b')
        rep('audit',2,d1,q[0],t+'a3');rep('memo',2,d1,q[1],t+'alt3');rep('inspection',2,d2,q[2],t+'c');rep('inspection',2,d3,q[3],t+'d');rep('inspection',0,X,p1,t+'sup')if 0 else None
        return X
    X=chain('T:');chain('D1:');chain('D2:')
    a=next(f for f in F if f['tag']=='T:a1');rep('inspection',1,a['v'],next(f for f in F if f['tag']=='T:a2')['v'],'T:sup2')   # chống đỡ độc lập cho chặng 2
    r.shuffle(F);n=8;C=[F[i*len(F)//n:(i+1)*len(F)//n] for i in range(n)];g=lambda t:next(f['id'] for f in F if f['tag']==t)
    EV={'none':None,'rev1':g('T:a1'),'rev3':g('T:a3'),'pres2':g('T:a2'),'irr':g('D1:a1')}
    return dict(w=w,X=X,q=f"Through which port does the depot assigned to the leader of project {X} ship?",F=F,C=C,EV=EV)
def solve(F,X,gone=None):
    x=X
    for h in range(3):
        c=sorted((RANK.index(f['rank']),f['v']) for f in F if f['h']==h and f['u']==x and f['id']!=gone)
        if not c:return None
        x=c[0][1]
    return x
if __name__!='__main__':sys.argv=['',os.environ.get('FMODEL','x'),'0']
MD=sys.argv[1];N=int(sys.argv[2]);CF=f"{H}/raw_{re.sub('[^a-z0-9]','_',MD)}.jsonl";C={};LK=threading.Lock();STOP=threading.Event()
if os.path.exists(CF):C={(z:=json.loads(l))['key']:z for l in open(CF)}
def ask(p,m):
    k=hashlib.md5((MD+p).encode()).hexdigest()
    if k not in C:
        for t in range(3):
            if STOP.is_set():raise RuntimeError('dừng vì hạn mức')
            try:
                with tempfile.TemporaryDirectory() as d:r=subprocess.run(['claude','-p','--safe-mode','--tools','','--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--system-prompt','You are a careful assistant.','--model',MD,'--effort','low','--output-format','json'],input=p,capture_output=True,text=True,cwd=d,timeout=240)
                z=json.loads(r.stdout)
                if z.get('is_error') or not z.get('result'):raise RuntimeError(json.dumps(z)[:3000])
                break
            except Exception as e:
                if re.search('usage limit|rate.?limit|quota|429',str(e),re.I):STOP.set()
                if t==2 or STOP.is_set():raise
        u=z['usage'];y=dict(key=k,prompt=p,text=z['result'],tin=u['input_tokens']+u['cache_creation_input_tokens']+u['cache_read_input_tokens'],tout=u['output_tokens'],models=sorted(z['modelUsage']))
        with LK:
            C[k]=y
            with open(CF,'a') as G:G.write(json.dumps(y,ensure_ascii=False)+'\n')
    y=C[k];m['tin']+=y['tin'];m['tout']+=y['tout'];m['calls']+=1;return y['text'].strip()
CARE=" After reading, some reports may be withdrawn, and the answer must then be worked out again from this memory alone, without access to the text. Keep whatever would be needed for that."
def mem(y,B,care,m):
    M='(empty)';over=0
    for c in y['C']:
        M=ask(f"You read a long text section by section and keep a memory for answering a question at the end.\n{RULE}\n\nQuestion: {y['q']}\n\nCurrent memory:\n{M}\n\nNew section:\n"+'\n'.join(f['s'] for f in c)+f"\n\nWrite the updated memory. It replaces the current memory, so retain what is still useful for the question.{CARE if care else ''} At most {B} words. Output only the memory.",m)
        W=M.split()
        if len(W)>B:over+=1;M=re.match(r'(\s*\S+){%d}'%B,M).group(0)
    return M,over
def ans(y,src,name,ev,m):
    e=f"\nNotice: report {ev} has been withdrawn as invalid. Treat it as if it had never existed.\n" if ev else ''
    a=ask(f"{RULE}\n\n{name}:\n{src}\n{e}\nQuestion: {y['q']}\n\nWork it out briefly if needed, then end with one line: ANSWER: <port name, or NONE if it cannot be determined>",m);z=re.findall(r'ANSWER:\s*\**\s*([A-Za-z]+)',a);return z[-1] if z else 'KHONG_DOC_DUOC'
def bm25(y,q,k):
    T=[Counter(re.findall(r'\w+',f['s'].lower())) for f in y['F']];df=Counter(w for t in T for w in t);n=len(T);S=[sum(math.log(1+(n-df[a]+.5)/(df[a]+.5)) for a in set(re.findall(r'\w+',q.lower())) if t[a]) for t in T];return [y['F'][i]['s'] for i in sorted(sorted(range(n),key=lambda i:-S[i])[:k])]
def one(w):
    y=world(w);Z=dict(w=w,o={});K=[('GOAL120',120,0),('CARE120',120,1),('CARE60',60,1)]
    for nm,B,c in K:
        m=dict(tin=0,tout=0,calls=0);M,ov=mem(y,B,c,m);Z['o'][nm]=dict(mem=M,over=ov,build=m,a={e:ans(y,M,'Memory',i,m) for e,i in y['EV'].items()})
    m=dict(tin=0,tout=0,calls=0);Z['o']['RAW']=dict(a={e:ans(y,'\n'.join(f['s'] for f in y['F']),'Text',i,m) for e,i in y['EV'].items()},build=m)
    G=Z['o']['GOAL120']['mem'];m=dict(tin=0,tout=0,calls=0);L={}
    for e,i in y['EV'].items():
        s=bm25(y,f"{y['q']} {G} {i or ''}",12);L[e]=ans(y,G+'\n\nReports looked up again in the log:\n'+'\n'.join(s),'Memory',i,m)
    Z['o']['LOG']=dict(a=L,build=m);Z['gold']={e:solve(y['F'],y['X'],i) for e,i in y['EV'].items()};return Z
def report(R):
    E=list(R[0]['gold']);print(MD,len(R),'thế giới');print('nhánh'.ljust(9),*[e.rjust(6) for e in E],'| đổi(rev1,rev3)% | giữ(none,pres2,irr)% | tràn')
    ok=lambda z,a,e:int(z['o'][a]['a'][e].lower()==z['gold'][e].lower());P={}
    for a in R[0]['o']:
        P[a]=[100*sum(ok(z,a,e) for z in R for e in g)/len(R)/len(g) for g in(('rev1','rev3'),('none','pres2','irr'))]
        print(a.ljust(9),*[str(sum(ok(z,a,e) for z in R)).rjust(6) for e in E],f"| {P[a][0]:5.1f} | {P[a][1]:5.1f} |",sum(z['o'][a].get('over',0) for z in R),'| cũ khi đổi',sum(z['o'][a]['a'][e].lower()==z['gold']['none'].lower() for z in R for e in('rev1','rev3')),'| NONE',sum(z['o'][a]['a'][e].upper()=='NONE' for z in R for e in E))
    r=random.Random(0)
    for a,b in(('RAW','CARE120'),('RAW','LOG'),('RAW','CARE60'),('CARE120','GOAL120')):
        d=[sum(ok(z,a,e)-ok(z,b,e) for e in('rev1','rev3'))*50 for z in R];B=sorted(sum(r.choices(d,k=len(d)))/len(d) for _ in range(4000));print(f'{a}−{b} nhóm đổi {sum(d)/len(d):+.1f} [{B[100]:+.1f};{B[3900]:+.1f}]')
if __name__=='__main__':
    with ThreadPoolExecutor(6) as e:R=list(e.map(one,range(N)))
    json.dump(R,open(f"{H}/res_{re.sub('[^a-z0-9]','_',MD)}.json",'w'),ensure_ascii=False,indent=1);report(R)
