"""Phân tích plan2 từ cache, không gọi model. Tách: đọc được kế hoạch · báo thiếu khi THIẾU · báo nhầm khi ĐỦ · mục nêu đầu tiên có kéo đúng đoạn chặng k · bản sao của truy vấn chung trên cùng câu."""
import plan2 as Z;from plan2 import *
from ent import fillup
import math
def go(M):
    C={}
    for l in open(f'cache_plan2{M}.jsonl'):
        if l.endswith('\n'):k,v=json.loads(l);C[k]=v
    import hashlib
    def llm(p,mx):return C[hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()]
    o={}
    for r in json.load(open('../parser_pilot/data/musique16k_diag.json')):
        ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];H=r['hops'];k=random.Random('0'+r['id']).randint(1,len(H)-1);J=[num.index(int(h['doc'])) for h in H]
        if J[k] in J[:k]:continue
        try:
            Pn=[h['q'] for h in H] if M=='G' else plan(r['input'],llm);x=dict(k=k,n=len(H),plan=Pn)
            for nm,m in(('T',k),('D',len(H))):
                F=[(ix.fl[i][0],{'evidence':h['text'],'answer':h['a']},h['text']) for h,i in zip(H[:m],J)];x[nm]=resolve(Pn,fill(Pn,F,llm),F,ix) if Pn else []
        except KeyError:continue
        A=[h['a'] for h in H[:k]];sn=set(J[:k]);g=bm(ix,r['input']+' '+' '.join(A),sn);w=([y for y in x['T'] if y['state']!='VERIFIED' and not y['open']] or [y for y in x['T'] if y['state']!='VERIFIED'])[:1]
        x|=dict(bT=bool(w),bD=any(y['state']!='VERIFIED' for y in x['D']),hg=J[k] in g,hw=bool(w) and J[k] in bm(ix,w[0]['need'],sn),ht=J[k] in V.target(w,ix,sn,g)[0],hl=J[k] in V.entity(A[-1:],ix,sn,g),last=k==len(H)-1);o[r['id']]=x
    return o
R={M:go(M) for M in 'PG'};I=[i for i in R['P'] if i in R['G']]
for M in 'PG':
    X=[R[M][i] for i in I];n=len(X);s=lambda f,Y=X:sum(map(f,Y));tp,fp=s(lambda x:x['bT']),s(lambda x:x['bD'])
    print(f"{M} n={n} | kế hoạch rỗng {s(lambda x:not x['plan'])}, đúng số bước {s(lambda x:len(x['plan'] or [])==x['n'])} | báo khi THIẾU {tp}, báo khi ĐỦ (nhầm) {fp} → J={100*(tp-fp)/n:.0f} điểm | phủ: chung {s(lambda x:x['hg'])}, chỉ mục nêu {s(lambda x:x['hw'])}, 3 nhắm+2 chung {s(lambda x:x['ht'])}, last {s(lambda x:x['hl'])}")
    for t,c in(('thiếu đúng 1 chặng',True),('thiếu nhiều hơn',False)):Y=[x for x in X if x['last']==c];print('   ',t,len(Y),'báo',s(lambda x:x['bT'],Y),'| mục nêu kéo đúng đoạn',s(lambda x:x['hw'],Y))
d=[(R['P'][i]['bT']-R['P'][i]['bD'])*100 for i in I];r=random.Random(0);z=sorted(sum(r.choices(d,k=len(d)))/len(d) for _ in range(4000));print(f'P: báo THIẾU − báo ĐỦ {sum(d)/len(d):+.0f} [{z[100]:+.0f};{z[-101]:+.0f}]')
for t in('T','D'):
    B=[(i,R['P'][i]) for i in I if R['P'][i]['b'+t]==(t=='D')][:7];print('BỎ SÓT' if t=='T' else 'BÁO NHẦM');[print(' ',i,x['k'],[(y['need'][:75],y['value'][:25],y['state'][:5]) for y in x[t]]) for i,x in B]
