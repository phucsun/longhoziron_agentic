"""Thước thứ ba: độ phủ đoạn vàng CUỐI CÙNG theo câu khi áp chính sách đọc (quỹ đạo cố định, hụt có thể được bù ở vòng sau; sổ dựng lại theo đúng những gì chính sách đã đọc). Hệ số từ nửa kia; ngưỡng QUÉT trên tập đo; chi phí ở mức phủ c = chi phí thấp nhất đạt ≥c. Bootstrap chỉ nhận mẫu có đủ mọi mức như ước lượng điểm."""
import json,random,math,os,sys
from est import newton,tk,jac,ALL,V
sys.path[:0]=['../arch_pilot'];cw=os.getcwd()
import p8_closed as P8
os.chdir(cw)
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'../parser_pilot/data/{s}_100.json'))};O=json.load(open('rounds.json'));h={k[0]:v[0]['h'] for k,v in V.items()}
SC={}
for o in O:
    ix=P8.IX(CT[o['id']]);SC[o['id']]=([c for c,_ in ix.fl],len(ix.K),[ix(r['q']) for r in o['R']])
def run(o,pol):
    co,K,S=SC[o['id']];L=set();rd=0;sq=[]
    for t,r in enumerate(o['R']):
        s=S[t];m=max(s) or 1;q=tk(r['q']);g=max([jac(q,x) for x in sq],default=0);sq.append(q);C=[c for c in range(K) if pol(max([s[j] for j in range(len(s)) if co[j]==c and j not in L] or [0])/m,t,g)];rd+=len(C);L|={j for j in r['led'] if co[j] in C}
    G=set(o['g']);full=set().union(*[set(r['led']) for r in o['R']])&G;return rd,len(L&G),len(full),int(full<=L)
KEEP={};LL=[];DROP=0
for te in('0_140','140_256'):
    tr=[x for x in ALL if x['h']!=te];Q=[o for o in O if h[o['id']]==te];W=sum(len(o['R']) for o in Q);m0=newton([[x['loc']] for x in tr],[x['det'] for x in tr]);m3=newton([x['F']['G'][:3] for x in tr],[x['det'] for x in tr]);print('\nđo',te,'(ngưỡng quét; so ở cùng độ phủ)')
    P={'M0':lambda th:lambda l,t,g:m0([l])>=th,'3 tín hiệu':lambda th:lambda l,t,g:m3([l,min(t,8)/8,g])>=th,'M0 + cắt sau vòng 6':lambda th:lambda l,t,g:t<6 and m0([l])>=th}
    for n,f in P.items():
        o=[]
        for th in(.02,.03,.05,.07,.1,.13,.17,.22,.3,.4):
            z=[run(x,f(th)) for x in Q];o.append((sum(a for a,*_ in z)/W,100*sum(b for _,b,*_ in z)/sum(c for *_,c,_ in z),100*sum(d for *_,d in z)/len(z)))
        print(f'  {n:20s}',' '.join(f'{a:.2f}:{b:.1f}/{c:.0f}' for a,b,c in o))
    # chênh chi phí trung bình ở độ phủ 95–99%, bootstrap theo câu
    TH=[.015*1.16**k for k in range(24)];Z={n:[[run(x,f(th)) for x in Q] for th in TH] for n,f in P.items()};L=[len(x['R']) for x in Q];LL+=L
    for n in Z:KEEP.setdefault(n,[[] for _ in TH]);[KEEP[n][k].extend(Z[n][k]) for k in range(len(TH))]
    def co(n,I):
        w=sum(L[i] for i in I);p=sorted((100*sum(z[i][1] for i in I)/sum(z[i][2] for i in I),sum(z[i][0] for i in I)/w) for z in Z[n]);o=[]
        for c in(95,96,97,98,99)[:5-DROP]:
            y=[b for a,b in p if a>=c];o.append(min(y) if y else None)
        return o
    r=random.Random(0);BS=[r.choices(range(len(Q)),k=len(Q)) for _ in range(300)]
    def d(u,v,I):
        z=[(a,b) for a,b in zip(co(u,I),co(v,I)) if a is not None and b is not None];return 100*(sum(a for a,_ in z)/sum(b for _,b in z)-1) if len(z)==5-DROP else None
    for u,v in(('3 tín hiệu','M0'),('M0 + cắt sau vòng 6','M0'),('3 tín hiệu','M0 + cắt sau vòng 6')):
        p=d(u,v,range(len(Q)));z=sorted(x for x in(d(u,v,I) for I in BS) if x is not None);print(f'  {u} so {v}:',f'{p:+.1f}% [{z[len(z)//40]:+.1f};{z[-len(z)//40]:+.1f}] ({len(z)}/300 mẫu)' if p is not None else 'mốc không đạt đủ mức phủ')
print('\ngộp hai nửa (hệ số luôn khớp ở nửa kia), 2000 mẫu');Z=KEEP;L=LL;A=range(len(L))
for DROP,ten in((0,'95–99%'),(1,'95–98%')):
    r=random.Random(1);BS=[r.choices(A,k=len(L)) for _ in range(2000)]
    for u,v in(('3 tín hiệu','M0'),('3 tín hiệu','M0 + cắt sau vòng 6')):
        p=d(u,v,A);z=sorted(x for x in(d(u,v,I) for I in BS) if x is not None);print(f'  phủ {ten}: {u} so {v}:',f'{p:+.1f}% [{z[len(z)//40]:+.1f};{z[-len(z)//40]:+.1f}] ({len(z)}/2000 mẫu đủ mức)' if p is not None and z else 'không đủ mức chung')
