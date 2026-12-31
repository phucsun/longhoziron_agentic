# BM25 tìm đúng đoạn hỗ trợ không? rest.json (ngoài test). Điền tên vàng / không điền / câu hỏi gốc.
import json,re,math,collections
from ext import show
from ext2 import nz
D=json.load(open('rest.json'))
def rank(P,q):
    T=[nz(p) for p in P];df=collections.Counter(w for t in T for w in set(t));N=len(T);al=sum(map(len,T))/N;s=[]
    for t in T:
        c=collections.Counter(t);s.append(sum(math.log(1+(N-df[w]+.5)/(df[w]+.5))*c[w]*2.2/(c[w]+1.2*(.25+.75*len(t)/al)) for w in set(nz(q)) if w in c))
    return sorted(range(N),key=lambda i:-s[i])
r={}
for d in D:
    for k,s in enumerate(d['steps']):
        qs={'đã điền':re.sub(r'#\d',lambda m:d['gold'][int(m[0][1:])-1],s),'chưa điền':re.sub(r'#\d','',s),'câu gốc':d['q']}
        for n,q in qs.items(): r.setdefault((n,min(k,1)),[]).append(rank(d['P'],q.replace('>>',' ')).index(d['sup'][k]))
for (n,k),v in sorted(r.items()): print(n,'bước 1' if k==0 else 'bước 2+','n',len(v),{f'recall@{j}':round(sum(x<j for x in v)/len(v),2) for j in (1,3,5)})
