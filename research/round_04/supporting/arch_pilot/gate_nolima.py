"""Cổng CPU (tài liệu 36, mục 8): trên NoLiMa, BM25 bỏ sót bao nhiêu? Kho ~112K token, đoạn ~100 từ, chèn kim vào đoạn ngẫu nhiên. python3 -I gate_nolima.py <thư mục dữ liệu>"""
import json,math,random,re,string,sys
from collections import Counter
P=sys.argv[1];nz=lambda s:[w for w in re.sub('['+re.escape(string.punctuation)+']',' ',s.lower()).split() if w not in('a','an','the')]
N=json.load(open(P+'/needle_set.json'));R=random.Random(0);H=[]
for b in(1,2,3): w=open(f'{P}/b{b}.txt').read().split()[:86000];H.append([' '.join(w[i:i+100]) for i in range(0,len(w),100)])
IDX=[]
for h in H: T=[Counter(nz(x)) for x in h];IDX.append((T,Counter(w for t in T for w in t),sum(sum(t.values()) for t in T)/len(T)))
res={}
for n in N:
    for tid,t in n['tests'].items():
        for hop,q in n['questions'].items():
            for b in(0,1,2):
                ch=R.choice(n['character_set']);a=t['input_args'];f=lambda s:re.sub(r'\{(\d)\}',lambda m:a[int(m[1])-1],s.replace('{CHAR}',ch))
                T,df,L=IDX[b];j=R.randrange(len(T));T=T[:];old=T[j];T[j]=old+Counter(nz(f(n['needle'])));df=df.copy()
                for w in T[j]: df[w]+=w not in old
                Q=set(nz(f(q)));M=len(T);S=[sum(math.log(1+(M-df[w]+.5)/(df[w]+.5))*x[w]*2.5/(x[w]+1.5*(.25+.75*sum(x.values())/L)) for w in Q if x[w]) for x in T]
                r=1+sum(s>S[j] for s in S)+sum(s==S[j] for s in S[:j]);res.setdefault(hop,[]).append(r)
print('đoạn/kho',[len(h) for h in H])
for k,v in res.items(): v.sort();print(k,'n',len(v),{f'top-{m}':f'{100*sum(r<=m for r in v)/len(v):.0f}%' for m in(5,10,25,100)},'hạng trung vị',v[len(v)//2])
