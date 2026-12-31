"""SUP-1 bộ B: cặp đối chứng từ MuSiQue diag (phát triển). Mỗi câu hỏi 2 bản: ĐỦ (mọi chặng) và THIẾU (cả hai bản đều có thêm cùng 1 mảnh nhiễu; một chặng bị thay bằng câu của đoạn nhiễu khó).
Khớp: cùng câu hỏi, cùng số mảnh, cùng định dạng [tiêu đề] câu, độ dài mảnh thay ±40%, cùng thứ tự xáo, CÙNG đáp án dự kiến trong cặp (nên đáp án dự kiến không lộ nhãn).
Nhãn đủ/thiếu theo cấu tạo dữ liệu, không do model gán. 10 câu có đáp án dự kiến đúng, 10 câu sai (đáp án chặng trước chặng cuối)."""
import sys,json,re,random;sys.path[:0]=['../verify','../actions'];import loop as L
from run import norm
D=json.load(open('../parser_pilot/data/musique16k_diag.json'));R=random.Random(57);R.shuffle(D);o=[];nq=0;seen={}
sent=lambda p:[s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z"])',p.split('\n',1)[-1]) if len(s.split())>=6]
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];H=r['hops'];J=[num.index(int(h['doc'])) for h in H];A=[h['a'] for h in H];T=lambda j:ix.P[j].split('\n')[0]
    if len(set(J))<len(J) or not all(norm(a) in norm(T(j)+' '+h['text']) for a,h,j in zip(A,H,J)) or max(len(h['text']) for h in H)>700 or norm(A[-1]) in norm(r['input']):continue
    if seen.get(norm(A[-1]),0)>=2:continue
    ks=[k for k in range(len(H)) if sum(norm(A[k]) in norm(T(j)+' '+h['text']) for j,h in zip(J,H) if j!=J[k])==0 or k<len(H)-1];pref=[len(H)-1] if nq%2 else [0,1] if nq%4==0 else [1,0];want=next((k for k in pref if k in ks and k<len(H)),None)
    if want is None:continue
    sub=re.sub(r'#(\d+)',lambda m:A[int(m[1])-1],H[want]['q']);s=ix(sub);g=H[want]['text'];best=None
    for j in sorted(range(ix.N),key=lambda j:-s[j])[:40]:
        if j in J or norm(A[want]) in ix.n[j] or norm(A[-1]) in ix.n[j]:continue
        c=[x for x in sent(ix.P[j]) if .6<=len(x)/len(g)<=1.4]
        if c:best=(T(j),max(c,key=lambda x:len(set(norm(x).split())&set(norm(sub+' '+r['input']).split()))));break
    if not best:continue
    right=(nq//2)%2==0;cand=A[-1] if right else A[-2]
    if not right and norm(A[-2])==norm(A[-1]):continue
    ex=next(((T(j),x[0]) for j in sorted(range(ix.N),key=lambda j:-ix(r['input'])[j]) if j not in J and T(j)!=best[0] and norm(A[-1]) not in ix.n[j] and (x:=[y for y in sent(ix.P[j]) if len(y)<300])),None)
    if not ex:continue
    F=[(T(j),h['text']) for j,h in zip(J,H)]+[ex];G=F[:];G[want]=best;P=list(range(len(F)));R.shuffle(P)
    for suf,X in((1,F),(0,G)):o.append(dict(id=f"{r['id']}|{'suf' if suf else 'ins'}",q=r['input'],frag=[f'[{X[i][0]}] {X[i][1]}' for i in P],cand=cand,suf=suf,cand_ok=int(right),gold=r['answers'],hop=want,n=len(H),sub=sub))
    nq+=1;seen[norm(A[-1])]=seen.get(norm(A[-1]),0)+1
    if nq==20:break
json.dump(o,open('setB.json','w'),ensure_ascii=False,indent=1);print(nq,'câu,',len(o),'mẫu')
import statistics as st
for v in(1,0):Z=[x for x in o if x['suf']==v];print('đủ' if v else 'thiếu','số mảnh TB',st.mean(len(x['frag']) for x in Z),'ký tự TB',st.mean(sum(map(len,x['frag'])) for x in Z),'đáp án đúng',sum(x['cand_ok'] for x in Z),'chuỗi đáp án dự kiến có trong mảnh',sum(norm(x['cand']) in norm(' '.join(x['frag'])) for x in Z))
