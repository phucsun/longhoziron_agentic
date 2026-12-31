import json,random
from collections import Counter,defaultdict
O=json.load(open('rounds.json'))
def first(o,k):   # số vòng cần để có đủ mọi đoạn vàng; None nếu không bao giờ
    s=set()
    for t,r in enumerate(o['R']):
        s|=set(r[k])
        if set(o['g'])<=s: return t+1
def tb(x): return sum(x)/max(1,len(x))
def ti(a,b): return f'{a}/{b}={100*a/max(1,b):.0f}%'
W=sum(len(o['R'])*o['nch'] for o in O);print(f'{len(O)} câu, {sum(len(o["R"]) for o in O)} vòng, {W} lượt đọc chunk')
for k,n in(('raw','reader trích được (định nghĩa oracle cũ)'),('led','LEAD nhận được'),('named','lead nhận được VÀ câu trích nêu tên đối tượng')):
    f={o['id']:first(o,k) for o in O};D=[o for o in O if f[o['id']]];ex={o['id']:len(o['R'])-f[o['id']] for o in D};tot=sum(ex.values())
    z=sorted(ex.values(),reverse=True);c=0;i=0
    while c<.8*tot:c+=z[i];i+=1
    print(f'\n## {n}\n  đủ ở vòng nào đó: {ti(len(D),len(O))}; vòng thừa sau khi đủ: {ti(tot,sum(len(o["R"]) for o in O))}; 80% vòng thừa nằm ở {i} câu; câu max_iter chiếm {ti(sum(ex[o["id"]] for o in D if o["status"]=="max_iter"),tot)}')
    print('  phân bố số vòng thừa:',dict(sorted(Counter(ex.values()).items())))
    for t in sorted({o['type'] for o in O}): X=[o for o in D if o['type']==t];print(f'    {t:18s} {len(X)} câu, thừa TB {tb([ex[o["id"]] for o in X]):.2f}, chiếm {ti(sum(ex[o["id"]] for o in X),tot)}')
    a=[o['strict'] for o in D];b=[o['strict'] for o in O if not f[o['id']]];print(f'  đúng cuối (strict): khi từng đủ {ti(sum(a),len(a))}; khi chưa bao giờ đủ {ti(sum(b),len(b))}')
# vòng thừa theo nghĩa cũ: lead đã nhận/nêu tên chưa?
C=Counter();lab=[]
for o in O:
    f=[first(o,k) for k in('raw','led','named')]
    for t in range(len(o['R'])):
        if f[0] and t>=f[0]: C['lead chưa nhận đủ' if not f[1] or t<f[1] else 'nhận đủ, nhưng có câu trích không nêu tên' if not f[2] or t<f[2] else 'nhận đủ và nêu tên']+=1
print('\nVòng mà oracle cũ gọi là "đã đủ":',dict(C))
# sau vòng đầu tiên lead nhận đủ: có nêu tên hết ngay không -> số vòng thêm
X=defaultdict(list)
for o in O:
    f=first(o,'led')
    if f:
        s=set()
        for r in o['R'][:f]:s|=set(r['named'])
        X[o['type'],len(set(o['g'])-s)>0].append((len(o['R'])-f,o['strict'],o['status']=='max_iter'))
for k,v in sorted(X.items()): print(f'  {k[0]:18s} {"thiếu tên" if k[1] else "đủ tên  "} {len(v)} câu | vòng thừa TB {tb([a for a,*_ in v]):.2f}, dừng ngay {ti(sum(a==0 for a,*_ in v),len(v))}, max_iter {sum(m for *_,m in v)}, đúng {ti(sum(s for _,s,_ in v),len(v))}')
