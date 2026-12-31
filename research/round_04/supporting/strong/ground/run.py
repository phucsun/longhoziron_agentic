"""GROUND-1. python3 ground/run.py MODEL (claude-opus-5-5 | claude-haiku-5-5)"""
import sys,json,re,os,hashlib,threading,subprocess,tempfile,random,math
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
sys.path[:0]=['gap'];from join2 import canon
MD=sys.argv[1];DATA=sys.argv[2] if len(sys.argv)>2 else 'ground/data.json';TAG=MD.split('-')[1]+('' if 'data.json' in DATA else '_'+os.path.basename(DATA)[:-5]);D=json.load(open(DATA));F=f'ground/raw_{TAG}.jsonl';C={};LK=threading.Lock();STOP=threading.Event()
if os.path.exists(F):C={(z:=json.loads(l))['key']:z for l in open(F)}
G=open(F,'a');SYS="You are a careful reader."
def ask(p,m):
    k=hashlib.md5(p.encode()).hexdigest()
    if k not in C:
        for t in range(3):
            if STOP.is_set():raise RuntimeError('dừng vì hạn mức')
            try:
                with tempfile.TemporaryDirectory() as d:r=subprocess.run(['claude','-p','--safe-mode','--tools','','--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--system-prompt',SYS,'--model',MD,'--effort','low','--output-format','json'],input=p,capture_output=True,text=True,cwd=d,timeout=240)
                z=json.loads(r.stdout)
                if z.get('is_error') or not z.get('result'):raise RuntimeError(str(z)[:200])
                break
            except Exception as e:
                if re.search('limit|quota|429',str(e),re.I):STOP.set()
                if t==2:raise
        u=z['usage'];y=dict(key=k,prompt=p,text=z['result'],tin=u['input_tokens']+u['cache_creation_input_tokens']+u['cache_read_input_tokens'],tout=u['output_tokens'],models=sorted(z['modelUsage']))
        with LK:C[k]=y;G.write(json.dumps(y,ensure_ascii=False)+'\n');G.flush()
    y=C[k];m['tin']+=y['tin'];m['tout']+=y['tout'];m['calls']+=1;return y['text'].strip()
STR="Use only the text. If the text does not establish the answer, reply NONE. If the text gives conflicting answers, reply with all of them separated by a semicolon."
def full(y,m,strict):return ask('Text:\n'+'\n'.join(y['sents'])+f"\n\nQuestion: {y['q']}\n\n"+(STR+' ' if strict else '')+"Reply with the shortest possible answer only.\nAnswer:",m)
def seq(y,m):
    S=y['sents'];T=[Counter(canon(s).split()) for s in S];N=len(S);df=Counter(w for t in T for w in t);cur=[None]
    H=[lambda x:f"Who is the author of {y['q'].split('author of ')[1].split(' died')[0]}?",lambda x:f'In which town did {x} die?',lambda x:f'On which river does {x} lie now?']
    for h in H:
        o=[]
        for x in cur[:3]:
            q=h(x);w=canon(q).split();sc=[sum(math.log(1+(N-df[a]+.5)/(df[a]+.5)) for a in set(w) if t[a]) for t in T];I=sorted(sorted(range(N),key=lambda j:-sc[j])[:5]);a=ask('Text:\n'+'\n'.join(S[j] for j in I)+f"\n\nQuestion: {q}\n\n{STR} Reply with the shortest possible answer only.\nAnswer:",m).split('\n')[0].strip(' .*')
            if not re.match(r'\W*none',a,re.I):o+=[b.strip() for b in a.split(';')]
        cur=list(dict.fromkeys(o))
        if not cur:return 'NONE'
    return '; '.join(cur)
REL="1. who wrote [any] (entity: the work; value: the author)\n2. in which town [any] died (entity: the person; value: the town)\n3. on which river [any] lies (entity: the town; value: the river)"
def chunks(y):n=len(y['sents'])//2;return [y['sents'][:n],y['sents'][n:]],n
def t0(y,m):
    R=[];K,n=chunks(y)
    for c in K:
        a=ask('Text:\n'+'\n'.join(c)+f"\n\nRelations to look for, where [any] stands for any entity:\n{REL}\n\nList every fact the text states for one of these relations, for whatever entity it is about. One per line: relation number | entity | value. Write NONE if there is none.",m)
        for l in a.splitlines():
            z=[x.strip(' *`') for x in l.strip().strip('|').split('|')]
            if len(z)==3 and re.fullmatch(r'\d\.?',z[0]):R.append((int(z[0][0]),z[1],z[2]))
    return R
def t1(y,m):
    R=[];K,n=chunks(y)
    for i,c in enumerate(K):
        a=ask('Text:\n'+'\n'.join(f'[{i*n+j+1}] {s}' for j,s in enumerate(c))+f"\n\nRelations to look for, where [any] stands for any entity:\n{REL}\n4. another name of [any] (entity: one name; value: the other name of the same person or place)\n\nRecord every statement in the text about one of these relations, for whatever entity it is about, including statements that are denied or no longer true. One per line, exactly 8 columns:\nrelation number | entity name | descriptor given for the entity, or - | value name | descriptor given for the value, or - | asserted or denied | current or past-only | sentence number\nA past event such as a death is current. Use past-only only for a state the text says no longer holds. Put only the bare name in the name columns. Write NONE if there is none.",m)
        for l in a.splitlines():
            z=[x.strip(' *`[]') for x in l.strip().strip('|').split('|')]
            if len(z)==8 and re.fullmatch(r'\d\.?',z[0]):R.append([int(z[0][0])]+z[1:])
    return R
des=lambda s:'' if s in('-','','none') else canon(s)
def join0(y,R):return join1(y,[[r,u,'-',v,'-','asserted','current','0'] for r,u,v in R],alias=False)
def join1(y,R,desc=True,status=True,time=True,alias=True):
    W=canon(y['q'].split('author of ')[1].split(' died')[0]);P={}
    def fd(x):
        while P.get(x,x)!=x:x=P[x]
        return x
    if alias:
        for r in R:
            if r[0]==4:P[fd(canon(r[1]))]=fd(canon(r[3]))
    ok=lambda r:(not status or 'den' not in r[5].lower()) and (not time or 'past' not in r[6].lower());A={(None,'')};E=[r for r in R if ok(r)]
    for h in(1,2,3):
        B=set()
        for x,d in A:
            for r in E:
                if r[0]!=h:continue
                u,du=fd(canon(r[1])),des(r[2]) if desc else ''
                if h==1:hit=u==fd(W)
                else:hit=u==x and not(d and du and d!=du)
                if hit:B.add((fd(canon(r[3])),des(r[4]) if desc else ''))
        A=B
        if not A:return 'NONE'
    n={canon(z):z for z in y['rivers']};return '; '.join(sorted({n.get(x,x) for x,_ in A}))
def cite(y,R,m):
    s='\n'.join(f'[{i}] '+(' | '.join(map(str,r)) if len(r)==3 else ' | '.join(str(x) for x in r)) for i,r in enumerate(R,1));hd='relation | entity | value' if R and len(R[0])==3 else 'relation | entity | descriptor | value | descriptor | asserted/denied | current/past-only | sentence'
    a=ask(f"Facts extracted from a document. Columns: {hd}\nRelations: 1 = entity was written by value; 2 = entity died in value; 3 = entity lies on river value; 4 = entity and value are two names of the same thing.\n{s}\n\nQuestion: {y['q']}\n\nUse only these rows. For each step (author, town of death, river) give the row numbers that establish it, or MISSING. If any step is MISSING, the answer is NONE. If rows conflict, give all answers separated by a semicolon.\nReply in exactly this form:\nSTEPS: <rows> ; <rows> ; <rows>\nANSWER: <answer>",m);z=re.findall(r'ANSWER:\s*(.*)',a);return z[-1].strip(' *') if z else a[-100:]
def plain(y,R,m):return ask("Facts extracted from a document (relation | entity | value). Relations: 1 = entity was written by value; 2 = entity died in value; 3 = entity lies on river value.\n"+'\n'.join(' | '.join(map(str,r)) for r in R)+f"\n\nQuestion: {y['q']}\n\nReply with the shortest possible answer only.\nAnswer:",m)
def score(y,a):
    f={r for r in y['rivers'] if canon(r) in canon(a).split()};none=bool(re.search(r'\bnone\b|cannot|not (?:stated|establish|given|specified)|unknown',a,re.I)) and not f
    return dict(ok=int(f==set(y['gold']) if y['gold'] else not f),bogus=int(not y['gold'] and bool(f)),wrong=int(bool(y['gold']) and bool(f-set(y['gold']))),none=int(not f),lure=int(y['lure'] in f))
def one(y):
    M=lambda:dict(tin=0,tout=0,calls=0);o={};b0,b1=M(),M();R0=t0(y,b0);R1=t1(y,b1)
    for nm,b,fn in[('FULL-plain',M(),lambda m:full(y,m,0)),('FULL-strict',M(),lambda m:full(y,m,1)),('SEQ-strict',M(),lambda m:seq(y,m)),('JOIN-T0',dict(b0),lambda m:join0(y,R0)),('JOIN-T1',dict(b1),lambda m:join1(y,R1)),('PLAIN-T0',dict(b0),lambda m:plain(y,R0,m)),('CITE-T0',dict(b0),lambda m:cite(y,R0,m)),('CITE-T1',dict(b1),lambda m:cite(y,R1,m))]:
        a=fn(b);o[nm]=b|dict(a=a)|score(y,a)
    for nm,kw in[('−mô tả',dict(desc=False)),('−trạng thái',dict(status=False)),('−thời gian',dict(time=False)),('−bí danh',dict(alias=False)),('−cả bốn',dict(desc=False,status=False,time=False,alias=False))]:a=join1(y,R1,**kw);o[nm]=dict(a=a,tin=0,tout=0,calls=0)|score(y,a)
    return dict(id=y['id'],cond=y['cond'],w=y['w'],gold=y['gold'],T0=R0,T1=R1,o=o)
def report(Z):
    CON=list(dict.fromkeys(z['cond'] for z in Z));SU=CON[:6];IN=['missing','rel_sub','mention'];A=list(Z[0]['o'])
    print(MD,len(Z),'mẫu, mỗi điều kiện',len(Z)//len(CON));print(f"{'nhánh':13}",*[c[:8].rjust(8) for c in CON],'| đủ% | bừa% | xung% | token vào/ra')
    pc=lambda L:round(100*sum(L)/max(1,len(L)))
    for a in A:
        g=lambda cs,k:[z['o'][a][k] for z in Z if z['cond'] in cs];print(f'{a:13}',*[str(sum(g([c],'ok'))).rjust(8) for c in CON],'|',pc(g(SU,'ok')),'|',pc(g(IN,'bogus')),'|',pc(g(['conflict'],'ok')),'|',sum(z['o'][a]['tin'] for z in Z)//len(Z),sum(z['o'][a]['tout'] for z in Z)//len(Z))
    W=sorted({z['w'] for z in Z});r=random.Random(0)
    def ci(a,b,cs,k):
        d={w:[z['o'][a][k]-z['o'][b][k] for z in Z if z['w']==w and z['cond'] in cs] for w in W};f=lambda s:100*sum(sum(d[w]) for w in s)/sum(len(d[w]) for w in s);B=sorted(f([r.choice(W) for _ in W]) for _ in range(4000));return f"{f(W):+.1f} [{B[100]:+.1f}; {B[3900]:+.1f}]"
    for a,b in[('JOIN-T1','CITE-T1'),('JOIN-T1','JOIN-T0'),('CITE-T1','CITE-T0'),('JOIN-T1','FULL-strict'),('CITE-T0','PLAIN-T0')]:print(a,'−',b,'| đủ căn cứ',ci(a,b,SU,'ok'),'| bừa',ci(a,b,IN,'bogus'))
if __name__=='__main__':
    with ThreadPoolExecutor(6) as e:Z=list(e.map(one,D))
    json.dump(Z,open(f'ground/res_{TAG}.json','w'),ensure_ascii=False,indent=1);report(Z)
