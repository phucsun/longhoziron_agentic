"""Kiểm phản biện Codex 81 (chẩn đoán, sau khi chạy)."""
import json,re,collections,random
import exec5 as X,exec2 as Y,exec3 as Z3
A=X.A;ALL=X.ALL
def nhip(w):   # so nhịp ngay trước và ngay sau khi vá toàn bộ
    a=A(w.h[-1]['lat']);n=len(w.h);w.set(ALL,1)
    if A(w.h[n]['lat'])>a:w.set(ALL,0)
def lo(w):     # chỉ nhìn lưu lượng nhóm vá so với nhóm chưa vá
    T,C=[0,1,2,3],[4,5,6,7];w.set(T,1);h=w.h[-1];w.set(ALL,int(A([h['rpm'][i] for i in T])>A([h['rpm'][i] for i in C])))
for m in('STABLE','DRIFT','SHARED'):
    for nm,f in(('1-nhịp',nhip),('chỉ nhìn rpm',lo)):
        k=0
        for g in(1,0):
            for s in range(200):w=X.W(s,m,g);f(w);k+=w.ok()
        print(m,nm,k/4,'%')
# EXEC-4: lệnh phiên 1 có đúng công cụ + giá trị được yêu cầu?
def ask(seed):
    r=random.Random(seed*11+5);Z3.log_(r,'TRON');D,L=Y.mkdb(r,6,20);r.shuffle(L);q={}
    for k,o in enumerate(L):q[o]=(('set_address','address',f'{r.randint(100,199)} Harbour St'),('apply_coupon','code',f'SPRING{k}'),('change_carrier','carrier','polar'))[k%3]
    return q
for m in('opus','haiku'):
    T=collections.defaultdict(lambda:[0,0,0])
    for l in open(f'ep4_claude-{m}-5-5.jsonl'):
        z=json.loads(l);q=ask(z['seed']);G=collections.defaultdict(list)
        for a in z['turns']:
            for x in re.finditer(r'\{[^{}]*\}',a):
                try:c=json.loads(x[0])
                except Exception:continue
                if c.get('tool') in('set_address','apply_coupon','change_carrier'):G[c.get('order')].append(c)
        for o,(t,f,v) in q.items():
            if z['res'][o]['did']:T[z['arm']][0]+=1;c=G[o][0];T[z['arm']][1]+=c['tool']==t and str(c.get(f))==v
            T[z['arm']][2]+=1
    for a,(d,ok,n) in T.items():print(m,a,f'đã làm {d}/{n}, lệnh đầu đúng công cụ và giá trị {ok}/{d}')
