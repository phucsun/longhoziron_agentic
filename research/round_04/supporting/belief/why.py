"""Vì sao belief trung tính trên log? python3 why.py FILE [FILE_HUAN_LUYEN]. Oracle chỉ để chẩn đoán."""
import sys,json,re,random,math
from collections import defaultdict,Counter
import carry2 as K
A=K.idx(json.load(open(sys.argv[1]))['CH']);G=json.load(open(sys.argv[1]))['G'];k='loc'
TR=K.idx(json.load(open(sys.argv[2]))['CH']) if len(sys.argv)>2 else None
ids=sorted({x['id'] for x in A});random.Random(0).shuffle(ids);fo={i:j%5 for j,i in enumerate(ids)};Ms=[K.fit(TR,k)]*5 if TR else [K.fit([x for x in A if fo[x['id']]!=f],k) for f in range(5)];mo=lambda x:Ms[fo[x['id']]]
# nhu cầu oracle: đoạn còn thiếu có hạng BM25 tốt nhất dưới truy vấn đó
nd={}
for x in G:
    if not x['da']: q=(x['id'],x['t']);nd[q]=min(nd.get(q,(9e9,0)),(x['hang'],x['g']))
need={q:v[1] for q,v in nd.items()}
def bel(m,x,W):   # W(z): trọng số bằng chứng của vòng cũ z
    o=K.lo(K.P(m['y'],[x[k]]))
    for z in x['cu']:
        a,b=K.P(m['n1'],[z[k]]),K.P(m['n0'],[z[k]]);r=math.log(a/b) if z['non'] else math.log((1-a)/(1-b));o+=W(z)*r
    return K.sg(o)*K.P(m['d'],[x[k]])
SW=set('the a an of in on for and or to is was were who what when where which did do does by with from as at his her their film movie'.split())
tk=lambda q:{w for w in re.findall(r"\w+",q.lower()) if w not in SW}
Q={(x['id'],x['t']):x['q'] for x in A};any_non=defaultdict(int)
for x in A: any_non[x['id'],x['t']]+=x['non']
def kieu(i,t):   # chỉ dùng thông tin có lúc chạy
    a,b=tk(Q[i,t-1]),tk(Q[i,t]);j=len(a&b)/max(1,len(a|b));best=max(range(t),key=lambda s:(K.jac(tk(Q[i,s]),b),s))
    if j==1: return '1 y hệt (sau khi bỏ từ phụ)'
    if best<t-1 and K.jac(tk(Q[i,best]),b)>=.5: return '6 quay lại truy vấn cũ'
    if a<b: return '2 thêm từ'
    if b<a: return '3 bớt từ'
    if j>=.4: return '4 sửa một phần'
    return '5 đổi hẳn'
L=[x for x in A if x['t']>0 and x['miss']];R=K.grp(L,'y');RD=K.grp(L,'det')
reset=lambda x:x[k]
def tong(ten,s):
    o=[]
    for RR,y in((RD,'det'),(R,'y')):
        d=defaultdict(list);w=l=0
        for q,v in RR.items(): e=K.first(v,s,y)-K.first(v,reset,y);d[q[0]].append(e);w+=e<-1e-9;l+=e>1e-9
        o.append('%+.3f [%+.3f;%+.3f] thắng %d thua %d'%(*K.boot(d,1500),w,l))
    print(f'  {ten:58s}',' || '.join(o))
if __name__=='__main__':
    m0=lambda RR,y:sum(K.first(v,reset,y) for v in RR.values())/len(RR)
    print(f'DƯ ĐỊA thứ tự: đang đọc {m0(RD,"det"):.3f} (đích trích được, {len(RD)} vòng), {m0(R,"y"):.3f} (đích chứa đoạn, {len(R)} vòng); tối thiểu 1. Vòng đã trúng ngay chunk đầu: {sum(K.first(v,reset)==1 for v in RD.values())}/{len(RD)}, {sum(K.first(v,reset,"y")==1 for v in R.values())}/{len(R)}')
    V=defaultdict(list)
    for x in A:V[x['id'],x['t']].append(x)
    hit=sum(any(x['det'] for x in v) for v in V.values());ms=sum(v[0]['miss'] for v in V.values());ng=lambda v:sum(K.P(mo(x)['s0'],[x[k]])>=.1 for x in v)
    print(f'DƯ ĐỊA dừng: {len(V)} vòng; {len(V)-ms} vòng đã đủ bằng chứng, {ms-hit} vòng thiếu nhưng đọc hết vẫn hụt, {hit} vòng trúng được. Ngưỡng 0,1 đọc {sum(map(ng,V.values()))/len(V):.2f} chunk/vòng; oracle {hit/len(V):.2f}. Phần đọc thừa theo loại vòng (chunk/vòng toàn bộ): đủ rồi {sum(ng(v) for v in V.values() if not v[0]["miss"])/len(V):.2f}, vô vọng {sum(ng(v) for v in V.values() if v[0]["miss"] and not any(x["det"] for x in v))/len(V):.2f}, trúng được {sum(ng(v) for v in V.values() if any(x["det"] for x in v))/len(V):.2f}')
    pr=[(q[0],t) for q in need for t in [q[1]] if t>0 and (q[0],t-1) in need];same=sum(need[i,t]==need[i,t-1] for i,t in pr);print(f'H3 nhu cầu (oracle) giữ nguyên giữa hai vòng liền nhau còn thiếu: {same}/{len(pr)}')
    print('THỨ TỰ so với quên lịch sử (đích trích được || đích chứa đoạn)')
    tong('giữ nguyên lịch sử',lambda x:bel(mo(x),x,lambda z:1));tong('ORACLE: chỉ giữ bằng chứng khi CÙNG nhu cầu',lambda x:bel(mo(x),x,lambda z:need.get((z['id'],z['t']))==need.get((x['id'],x['t']))))
    tong('chỉ giữ khi truy vấn giống ≥0,4 (chạy được)',lambda x:bel(mo(x),x,lambda z:K.jac(tk(z['q']),tk(x['q']))>=.4))
    tong('ORACLE: tiên nghiệm đúng đoạn, bỏ BM25',lambda x:x['y'])
    print('THÔNG TIN trong lần im lặng trước: tỉ số trúng thật / dự đoán của mô hình chỉ-BM25, trên chunk vòng trước im lặng (1 = không có tin)')
    T={(x['id'],x['t'],x['c']):x for x in A};H=defaultdict(list)
    for x in L:
        z=T[x['id'],x['t']-1,x['c']];p=K.P(mo(x)['y'],[x[k]])*K.P(mo(x)['d'],[x[k]])
        if not z['non']: H[kieu(x['id'],x['t'])].append((x['id'],x['det'],p));H['tất cả'].append((x['id'],x['det'],p));H['sau vòng không chunk nào có tin' if not any_non[x['id'],x['t']-1] else 'sau vòng có tin'].append((x['id'],x['det'],p));H['CÙNG nhu cầu (oracle)' if need.get((x['id'],x['t']))==need.get((x['id'],x['t']-1)) else 'KHÁC nhu cầu (oracle)'].append((x['id'],x['det'],p))
    for n,v in sorted(H.items()):
        d=defaultdict(lambda:[0,0])
        for i,a,p in v: d[i][0]+=a;d[i][1]+=p
        I=list(d);r=random.Random(0);f=lambda S:sum(d[i][0] for i in S)/max(1e-9,sum(d[i][1] for i in S));b=sorted(f(r.choices(I,k=len(I))) for _ in range(1500));print(f'  {n:36s} chunk {len(v):4d}, câu {len(I):3d}: trúng {sum(a for _,a,_ in v):3d}, dự đoán {sum(p for *_,p in v):6.1f}, tỉ số {f(I):.2f} [{b[37]:.2f};{b[-37]:.2f}]')
