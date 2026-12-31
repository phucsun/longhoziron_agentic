"""Dừng TOÀN CỤC trên log E2: cắt cụt quỹ đạo sau vòng s. Phần bằng chứng tới lúc cắt đúng như thật; câu trả lời lúc cắt CHƯA biết (cần chạy lại, xem replay).
Báo: vòng tiết kiệm; câu 'mất bằng chứng' (đoạn vàng hoặc chuỗi đáp án tới sau lúc cắt), trong đó câu đang đúng; câu đang đúng bị cắt trước khi lead tự trả lời (rủi ro)."""
import json,re,random
from levels_lib import has,cmpq
O=json.load(open('rounds.json'));E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};N=lambda s:' '.join(s.lower().split())
for o in O:
    e=E[o['id']];led=set();ev='';o['new']=[];o['gt']=[];o['an']=[]
    for t,r in enumerate(o['R']):
        o['new'].append(len(set(r['led'])-led));led|=set(r['led']);ev+=' '.join(str(v.get('evidence'))+' '+str(v.get('answer')) for v in e['A']['rounds'][t]['found'].values())+' ';o['gt'].append(len(led&set(o['g'])));o['an'].append(has(e['gold'],ev))
    o['T']=len(o['R']);o['cmp']=cmpq(o,e)
def cap(k): return lambda o:min(k,o['T'])
def dry(m,mn=1):   # m vòng liền không có đoạn mới trong sổ
    def f(o):
        d=0
        for t in range(o['T']):
            d=0 if o['new'][t] else d+1
            if d>=m and t+1>=mn:return t+1
        return o['T']
    return f
def rep(m):
    def f(o):
        s=[];c=0
        for t,r in enumerate(o['R']):
            q=N(r['q']);c+=q in s;s.append(q)
            if c>=m:return t+1
        return o['T']
    return f
def orF(k):  # oracle: đủ mảnh
    return lambda o:next((t+1 for t in range(o['T']) if o['gt'][t]==len(set(o['g']))),o['T'])
def orA(o): return next((t+1 for t in range(o['T']) if o['gt'][t]==len(set(o['g'])) and (o['cmp'] or o['an'][t])),o['T'])
def orL(o): return max([t+1 for t in range(o['T']) if o['new'][t]] or [1])   # nhìn tương lai: vòng cuối còn đem về đoạn mới
def orM(o): return o['T'] if o['status']!='max_iter' else orL(o)
P={**{f'trần {k} vòng':cap(k) for k in(3,4,5,6,8,10)},**{f'{m} vòng liền không có đoạn mới':dry(m) for m in(1,2,3,4)},**{f'lặp y nguyên truy vấn {m} lần':rep(m) for m in(1,2)},'ORACLE đủ mảnh (định nghĩa cũ, lead nhận)':orF(0),'ORACLE đủ mảnh + có chuỗi đáp án':orA,'ORACLE nhìn tương lai: hết đoạn mới':orL,'ORACLE chỉ cắt câu chạy hết lượt':orM}
W=sum(o['T'] for o in O);print(f'{len(O)} câu, {W} vòng; {sum(o["strict"] for o in O)} đúng; câu max_iter: {sum(o["status"]=="max_iter" for o in O)} câu, {sum(o["T"] for o in O if o["status"]=="max_iter")} vòng ({100*sum(o["T"] for o in O if o["status"]=="max_iter")/W:.0f}%), đúng {sum(o["strict"] for o in O if o["status"]=="max_iter")}')
print(f'{"luật":44s} vòng tiết kiệm [CI] | nửa đầu/nửa sau | mất bằng chứng (đang đúng) | cắt câu đang đúng | cắt câu max_iter')
r=random.Random(0);BS=[r.choices(range(len(O)),k=len(O)) for _ in range(500)]
for n,f in P.items():
    s=[f(o) for o in O];z=sorted(100*(1-sum(s[i] for i in b)/sum(O[i]['T'] for i in b)) for b in BS);L=[o for o,k in zip(O,s) if o['gt'][-1]>o['gt'][k-1] or (not o['cmp'] and o['an'][-1]>o['an'][k-1])];C=[o for o,k in zip(O,s) if k<o['T'] and o['strict']]
    h=[100*(1-sum(s[i] for i in I)/sum(O[i]['T'] for i in I)) for I in(range(140),range(140,256))]
    print(f'{n:44s} {100*(1-sum(s)/W):4.0f}% [{z[12]:.0f};{z[-13]:.0f}] | {h[0]:.0f}/{h[1]:.0f} | {len(L)} ({sum(o["strict"] for o in L)}) | {len(C)} | {sum(k<o["T"] for o,k in zip(O,s) if o["status"]=="max_iter")}/24')
# vì sao câu có đáp án trong sổ vẫn hỏi: phân nhóm 258 vòng A
