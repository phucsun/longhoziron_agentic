"""Chỉ CPU. Đối thủ đơn giản: BM25 mức ĐOẠN, bỏ các đoạn đã gửi (BM25 phần dư), so với BM25 mức đoạn thường và mô hình lịch sử.
Đích chính: đoạn vàng MỚI ở lượt đọc lại. Cũng đo mặt hại: đoạn đã gửi nhưng sau này mới mang chuỗi đáp án."""
import io,contextlib
_b=io.StringIO()
with contextlib.redirect_stdout(_b): exec(open('redun.py').read())
def bmP(q,PT,df,N,L): return [sum(math.log(1+(N-df[w]+.5)/(df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/L)) for w in set(norm(q).split()) if t[w]) for t in PT]
j=0
for e in E:
    K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);B=[[re.sub(r'^Paragraph \d+: ','',b).strip() for b in re.split(r'(?:^|\n\n)(?=Paragraph \d+: )',k) if b.strip()] for k in K];fl=[(i,p) for i,b in enumerate(B) for p in b];PT=[Counter(norm(p).split()) for _,p in fl];N=len(PT);df=Counter(w for t in PT for w in t);L=sum(sum(t.values()) for t in PT)/N
    seen=[set() for _ in K];hist=[0]*len(K);ql=[]
    for r in e['A']['rounds']:
        S=bmP(r['q'],PT,df,N,L);m=max(S) or 1;up=[max([s for s,(i,p) in zip(S,fl) if i==c] or [0])/m for c in range(len(K))];rs=[max([s for s,(i,p) in zip(S,fl) if i==c and p not in seen[c]] or [0])/m for c in range(len(K))]
        for i,t in enumerate(r['raw']):
            if hist[i]: X[j]['bp'],X[j]['res']=up[i],rs[i];assert X[j]['id']==e['id'];j+=1
            un=re.match(r'\W*unknown\W*$',t.strip(),re.I);ps=set() if un else paras(str((parse_sub(t) or {}).get('evidence') or ''),K[i]);seen[i]|=ps;hist[i]+=1
assert j==len(X)
R=random.Random(0)
S={'BM25 chunk':lambda x:x['bm'],'BM25 đoạn':lambda x:x['bp'],'BM25 đoạn, phần dư':lambda x:x['res'],'phần dư + im lặng':lambda x:x['res']-.1*min(x['sil'],3)}
for y,l in(('y','bằng chứng MỚI'),('g','đoạn vàng MỚI')):
    for nm,f in S.items():
        O=sorted(X,key=lambda x:(-f(x)));tot=sum(x[y] for x in X);print(l,'|',nm,f'AUC {auc(f,y,X):.3f} | giữ khi đọc lại 10/25/50/75%:',[f"{100*sum(x[y] for x in O[:int(b*len(O))])/tot:.0f}" for b in(.1,.25,.5,.75)])
W={x['id'] for x in X if next(e for e in E if e['id']==x['id'])['A']['sub_em']}
print('chỉ câu PARSER đúng, đoạn vàng mới:',{nm:round(auc(f,'g',[x for x in X if x['id'] in W]),3) for nm,f in S.items()})
