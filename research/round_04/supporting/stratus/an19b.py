"""So ghép cặp theo CƠ CHẾ. Ngưỡng của đối chứng chọn trên dev để (a) cùng độ phủ với 'giữ tập + miền', hoặc (b) cùng mức rủi ro dev; rồi áp nguyên lên e15+e17."""
import json,random,collections
L=lambda w:[json.loads(l) for l in open(f'ep19_{w}.jsonl')]
dev,te=L('dev'),L('e15')+L('e17')
def st(R,k):
    can=sum(r['khong|None|0'][0] for r in R);X=[r[k] for r in R if r[k]];return 100*sum(x[1] for x in X)/max(1,can),100*sum(x[3] for x in X)/max(1,sum(x[2] for x in X)),sum(x[3] for x in X)
ref='tap|mien|0';c0,r0,_=st(dev,ref);K=[k for k in dev[0] if '|' in k]
print('dev tham chiếu',c0,r0);g=collections.defaultdict(list)
for r in te:g[r['seed']].append(r)
S=sorted(g);q=random.Random(0);BS=[q.choices(S,k=len(S)) for _ in range(2000)]
def cmp(k,nm):
    f=lambda ss:(lambda R:[a-b for a,b in zip(st(R,k)[:2],st(R,ref)[:2])])([r for s in ss for r in g[s]]);p=f(S);B=[f(b) for b in BS];ci=lambda i:(lambda v:f'[{v[50]:+.2f};{v[1949]:+.2f}]')(sorted(b[i] for b in B))
    m=[st(g[s],k)[2] for s in S];w=[st(g[s],ref)[2] for s in S]
    a,b,c=st(te,k);print(f"{nm:26s}{k:14s} dev {st(dev,k)[0]:5.1f}/{st(dev,k)[1]:.2f} | kiểm {a:5.1f}/{b:.2f} | Δphủ {p[0]:+.1f} {ci(0)} | Δsai {p[1]:+.2f} {ci(1)} | cơ chế có sai {sum(map(bool,m))}/24 (tập trung nhất {max(m)}/{c})")
print('tham chiếu trên e15+e17',st(te,ref))
for fam in('mot|gan','mot|nhanh','mot|bien','mot|ngau','tap|gan','tap|nhanh'):
    F=[k for k in K if k.startswith(fam)]
    cmp(min(F,key=lambda k:abs(st(dev,k)[0]-c0)),'cùng độ phủ trên dev')
    ok=[k for k in F if st(dev,k)[1]<=max(r0,.03)];
    if ok:cmp(max(ok,key=lambda k:st(dev,k)[0]),'cùng rủi ro trên dev')
cmp('mot|mien|0','cùng cổng miền');cmp('tap|None|0','tập, không cổng')
# mỗi điểm cổng: giữ tập so với một nghiệm, cùng cổng
print('CÙNG CỔNG, tập − một nghiệm, e15+e17')
for gt in('None|0','mien|0','nhanh|10','nhanh|20','nhanh|40','gan|0.2','gan|0.3'):
    a,b='tap|'+gt,'mot|'+gt;f=lambda ss:(lambda R:[x-y for x,y in zip(st(R,a)[:2],st(R,b)[:2])])([r for s in ss for r in g[s]]);p=f(S);B=[f(z) for z in BS];ci=lambda i:(lambda v:f'[{v[50]:+.2f};{v[1949]:+.2f}]')(sorted(x[i] for x in B));print(f'{gt:10s} Δphủ {p[0]:+.1f} {ci(0)} Δsai {p[1]:+.2f} {ci(1)}')
