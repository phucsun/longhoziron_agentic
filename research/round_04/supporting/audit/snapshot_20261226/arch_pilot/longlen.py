"""Chỉ CPU, quy tắc văn bản tất định, không dùng kết quả phương pháp nào.
(1) Tên cạnh tranh với đoạn vàng có tăng theo độ dài không: 112K đủ 800 đoạn vs cùng câu rút còn 100 đoạn (ghép cặp); 14K gốc để đối chiếu.
(2) BM25 theo CÂU HỎI GỐC chọn chunk giữ đoạn vàng tới đâu (không có truy vấn từng lượt ở 112K)."""
from common import *
import math,random
from collections import Counter
def ps(c): return [p.strip() for p in re.split(r'(?:^|\n)Document \d+:\n',c) if p.strip()]
ti=lambda p:p.split('\n')[0]
base=lambda t:' '+norm(re.sub(r'\([^)]*\)','',t)).strip()+' '
def load(f):
    o=[]
    for r in json.load(open(f)):
        G=[int(g) for g in r['evidence_idx']];o.append((r['input'],ps(r['context']),G,r['context'],r['type']))
    return o
A=load(P+'/data/2wiki_100.json');B=load('data_2wiki_800.json')
for n,X in(('14K',A),('112K',B)):
    z=[sum(base(ti(p[g-o])) in ' '+norm(q)+' ' for q,p,G,_,t in X for g in G if 0<=g-o<len(p)) for o in(0,1)];print(n,'kiểm gốc chỉ số: tiêu đề vàng nằm trong câu hỏi, nếu đếm từ 0:',z[0],'từ 1:',z[1])
O=int(__import__('os').environ.get('OFF','0'))
def comp(p,G):
    """(a) trùng tên sau khi bỏ ngoặc; (b) thêm lồng tên theo ranh giới từ"""
    a=b=0
    for g in G:
        x=base(ti(p[g]))
        if len(x)<6: continue
        for j,y in enumerate(p):
            if j in G: continue
            t=base(ti(y));same=t==x and y!=p[g];a|=same;b|=same or (len(t)>=6 and t!=x and (x in t or t in x))
    return a,b
R=random.Random(0)
def rep(n,L): print(f'{n}: trùng tên {sum(a for a,_ in L)}/{len(L)}, trùng hoặc lồng tên {sum(b for _,b in L)}/{len(L)}')
rep('14K gốc',[comp(p,[g-O for g in G]) for _,p,G,_,_ in A]);full=[comp(p,[g-O for g in G]) for _,p,G,_,_ in B];rep('112K đủ',full)
sub=[]
for _,p,G,_,_ in B:
    G=[g-O for g in G];rest=[j for j in range(len(p)) if j not in G];k=R.sample(rest,100-len(G));sub.append(comp([p[g] for g in G]+[p[j] for j in k],list(range(len(G)))))
rep('112K rút còn 100',sub)
print('ví dụ 112K:',[(q[:70],[ti(p[g-O]) for g in G]) for (q,p,G,_,_),(a,b) in zip(B,full) if a][:4])
for n,X in(('14K',A),('112K',B)):
    H=Counter();N=0;al=Counter();nk=0
    for q,p,G,c,_ in X:
        K=chunks(c,lambda s:len(s)/3.75,4096);nk+=len(K);T=[Counter(norm(k).split()) for k in K];L=sum(sum(t.values()) for t in T)/len(T);df=Counter(w for t in T for w in t)
        S=[sum(math.log(1+(len(T)-df[w]+.5)/(df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/L)) for w in set(norm(q).split()) if t[w]) for t in T];rk={k:r for r,k in enumerate(sorted(range(len(T)),key=lambda k:-S[k]))}
        rs=[]
        for g in G:
            f=next((k for k,x in enumerate(K) if p[g-O][:80] in x),None);assert f is not None;rs.append(rk[f]);N+=1
        for k in(1,2,3,5,8,14): H[k]+=sum(r<k for r in rs);al[k]+=all(r<k for r in rs)
    print(f'{n}: {nk/len(X):.1f} chunk/câu; đoạn vàng lọt top-k',{k:f'{100*v/N:.0f}%' for k,v in H.items()},'| đủ mọi đoạn vàng',{k:f'{100*v/len(X):.0f}%' for k,v in al.items()})
