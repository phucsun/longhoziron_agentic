import random,re,sys,json,time
from concurrent.futures import ThreadPoolExecutor
from cbe import call,parse,FN,LN,CI,F,S
from cbe2 import fit2
W={'f':'founded by','m':'married to','b':'born in','w':'won by'}; I={v:k for k,v in W.items()}
def inst(s,mode):
    r=random.Random(s*7+1); n=[a+' '+b for a,b in zip(r.sample(FN,14),r.sample(LN,14))]; c=r.sample(CI,4); f=r.sample(F,4); j=r.randrange(4)
    P=[[f'{n[2*i+1]} was born in {c[i]}.' for i in range(4)],[f'{n[2*i]} is married to {n[2*i+1]}.' for i in range(4)],[f'{f[i]} was founded by {n[2*i]}.' for i in range(4)]]
    if mode=='random':
        E=sum(P,[]); r.shuffle(E); P=[E[i::3] for i in range(3)]
    q,plan=f'In which city was the spouse of the founder of {f[j]} born?',['f','m','b']
    if mode=='late': P.append([f'The Halden Prize was won by {n[2*j+1]}.']); q,plan='In which city was the winner of the Halden Prize born?',['w','b']
    for k,p in enumerate(P): p.append(f'{n[8+k]} works with {n[9+k]}.'); r.shuffle(p)
    return q,c[j],plan,P
def ext(t):
    o=call(f'Convert the sentence to subject|relation|object. Allowed relations: born in, married to, founded by, won by. If the sentence states another relation, output NONE.\nAnn Poe was born in Turin. -> Ann Poe|born in|Turin\nSam Lee works with Ann Poe. -> NONE\nJoe Kim is married to Sue Orr. -> Joe Kim|married to|Sue Orr\nAcme was founded by Joe Kim. -> Acme|founded by|Joe Kim\nThe Orion Cup was won by Ann Poe. -> The Orion Cup|won by|Ann Poe\n{t} ->',30)
    return [(re.sub('^The ','',a),I[r],b) for a,r,b in parse(o) if r in I]
D={'f':'the founder of {}','m':'the spouse of {}','b':'the birthplace of {}','w':'the winner of {}','~f':'the company founded by {}','~m':'the spouse of {}','~b':'a person born in {}','~w':'the prize won by {}'}
def prose(E):
    o=[]
    for a,l,b in E:
        t=a
        for p in l.split(' > '): t=D[p].format(t)
        o.append(t[0].upper()+t[1:]+' is '+b+'.')
    return '\n'.join(o)
AC={}
def read(q,m):
    if (q,m) not in AC: AC[q,m]=call(f'Notes:\n{m or "(empty)"}\nQuestion: {q}\nTrace the notes step by step in at most 30 words, then write the final line "Answer: <city>".',90)
    o=AC[q,m]; return o.split('Answer:')[-1].strip(' .\n*') if 'Answer:' in o else ''
def llm(q,E,B):
    m=''
    for e in E:
        c='\n'.join('|'.join((a,W[r],b)) for a,r,b in e)
        m=call(f'You read a text in parts and keep a short memory.\nQuestion: {q}\nCurrent memory:\n{m or "(empty)"}\nNew part:\n{c}\nRelevant names may only be identified by later parts, so keep all candidate facts. When two facts share a middle person, merge them into one fact about the endpoints and drop the middle person, to save space. Rewrite the memory in at most {B} characters, one fact per line as subject|relation|object. Output only the new memory.',B//2)[:B]
    return m
def one(s):
    out=dict(seed=s)
    for mode in ('reverse','random','late'):
        q,a,plan,P=inst(s,mode); X=[sum((ext(t) for t in p),[]) for p in P]; out[mode]=dict(q=q,a=a,ext=X)
        full=len(S(sum(X,[]))); fw=len('\n'.join('|'.join((x,W[r],y)) for x,r,y in sum(X,[])))
        for f in ((45,100) if mode=='reverse' else (45,)):
            for name,con,pl in (('plan',1,plan),('blind',1,None),('none',0,None)):
                E=[]
                for c in X: E=fit2(E+[e for e in c if name=='blind' or e[1] in plan],q,full*f//100,con,pl)
                m=prose(E); out[f'{mode}|{f}|{name}']=(m,read(q,m),len(S(E)))
            if f==45: m=llm(q,X,fw*f//100); out[f'{mode}|{f}|llm']=(m,read(q,m),len(m))
    return out
if __name__=='__main__':
    a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; t=time.time()
    with ThreadPoolExecutor(2) as ex, open(f,'w') as g:
        for r in ex.map(one,range(a,b)): g.write(json.dumps(r)+'\n'); g.flush(); print(r['seed'],round(time.time()-t),flush=True)
