import json,re,sys,time,random,math,collections
sys.path.insert(0,'../musique')
from concurrent.futures import ThreadPoolExecutor
from ext2 import chat,nz,sim
from ext import show
def rank(P,q):
    T=[nz(p) for p in P];df=collections.Counter(w for t in T for w in set(t));N=len(T);al=sum(map(len,T))/N
    s=[sum(math.log(1+(N-df[w]+.5)/(df[w]+.5))*c[w]*2.2/(c[w]+1.2*(.25+.75*len(t)/al)) for w in set(nz(q)) if w in c) for t in T for c in [collections.Counter(t)]]
    return sorted(range(N),key=lambda i:-s[i])
M='gemma3:4b';w25=lambda s:' '.join(s.split()[:25])
def f1(p,a):
    x,y=nz(p),nz(a);c=sum(min(x.count(w),y.count(w)) for w in set(x));return 2*c/(len(x)+len(y)) if c else 0
def ask(note,q): 
    o=chat(M,f'Note: {note}\n\nQuestion: {q}\nAnswer in at most 6 words using only the note. If the note does not answer it, write NONE.',25) if note else 'NONE'
    return None if 'none' in o.lower()[:8] else o
def one(j):
    r,k=j;g=r['gold'];s=r['steps'][k];U=show([s])[3:];Bq=show([re.sub(r'#\d',lambda m:g[int(m[0][1:])-1],s)])[3:]
    neg=next(i for i in rank(r['P'],Bq) if i not in r['sup']);prev=[g[int(m)-1] for m in re.findall(r'#(\d)',s)] ;o={'id':r['id'],'k':k,'gold':g[k],'q':Bq}
    for tag,i in (('sup',r['sup'][k]),('neg',neg)):
        p=r['P'][i]
        z=chat(M,f'Paragraph: {p}\n\nQuestion ([X] is an unknown name): {U}\nIf the paragraph answers this question for some name X, write one line: X | answer (each at most 6 words, copied from the paragraph). Otherwise write NONE.',40).splitlines()[0:1]
        z=[t.strip(' .*"') for t in z[0].split('|')] if z else []
        o['triple_'+tag]=z[1] if len(z)==2 and any(sim(z[0],v) for v in prev) else None; o['triple_raw_'+tag]=z
        c=chat(M,f'Paragraph: {p}\n\nQuestion ([X] is an unknown name): {U}\nIf the paragraph answers this question for some name X, copy the one passage (at most 25 words) that contains both X and the answer. Otherwise write NONE.',50)
        c='' if c.lower().startswith('none') else w25(c); o['quote_note_'+tag]=c;o['quote_'+tag]=ask(c,Bq)
        S=re.split(r'(?<=[.!?]) ',p);b=S[rank(S,U.replace('[X]',''))[0]];o['raw_note_'+tag]=w25(b);o['raw_'+tag]=ask(w25(b),Bq)
    return o
if __name__=='__main__':
    D=json.load(open('../musique/rest.json'))[int(sys.argv[1]):int(sys.argv[2])];J=[(r,k) for r in D for k in range(1,len(r['steps']))];t=time.time()
    with ThreadPoolExecutor(2) as ex,open(sys.argv[3],'w') as f:
        O=[]
        for o in ex.map(one,J): O.append(o);f.write(json.dumps(o,ensure_ascii=False)+'\n');f.flush()
    n=len(O);H={a:[int(bool(o[a+'_sup']) and f1(o[a+'_sup'],o['gold'])>=.5) for o in O] for a in('triple','quote','raw')};N={a:[int(bool(o[a+'_neg'])) for o in O] for a in H}
    print('n',n,'giây',round(time.time()-t));[print(a,'đúng %.2f nhận nhiễu %.2f'%(sum(H[a])/n,sum(N[a])/n)) for a in H]
    ids=sorted({o['id'] for o in O});R=random.Random(0)
    def ci(x,y):
        g={i:[p-q for p,q,o in zip(x,y,O) if o['id']==i] for i in ids};z=[]
        for _ in range(3000): v=[d for i in R.choices(ids,k=len(ids)) for d in g[i]];z.append(sum(v)/len(v))
        z.sort();return '%+.2f [%+.2f, %+.2f]'%((sum(x)-sum(y))/n,z[75],z[2924])
    for b in('triple','raw'): print('quote −',b,'đúng',ci(H['quote'],H[b]),'nhiễu',ci(N['quote'],N[b]))
