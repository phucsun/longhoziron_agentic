"""Tiết kiệm của oracle đọc theo câu: phân bố, tập trung, bỏ outlier (độ nhạy, không phải kết quả chính)."""
import json,random,statistics as st
O={o['id']:o for o in json.load(open('../stopping/rounds.json'))};E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')}
r=lambda f:{(p:=l.strip().split('|'))[1]:p for l in open(f) if l.count('|')>=4}
A=r('labels_claude.txt');X=[]
for o in O.values():
    led=set();k=None
    for t,x in enumerate(o['R']):
        led|=set(x['led'])
        if set(o['g'])<=led:k=t+1;break
    n=len(o['R']);X.append(dict(id=o['id'],type=o['type'],n=n,cost=n*o['nch'],save=(n-k)*o['nch'] if k else 0,rs=n-k if k else 0,mx=o['status']=='max_iter',cap=max(0,n-6)*o['nch'],ty=o['type'][:20]))
def show(nm,K):
    v=sorted((x[K] for x in X),reverse=True);T=sum(x['cost'] for x in X);S=sum(v);q=lambda p:sorted(v)[int(p*(len(v)-1))];rl=sorted(100*x[K]/x['cost'] for x in X)
    print(f'{nm}: tổng {S}/{T} lượt đọc chunk = {100*S/T:.1f}%; mỗi câu TB {S/len(v):.2f}, trung vị {st.median(v)}, p75 {q(.75)}, p90 {q(.9)}, p95 {q(.95)}, max {v[0]}; % theo câu: TB {sum(rl)/len(rl):.1f}, trung vị {st.median(rl):.1f}; câu có lợi {sum(a>0 for a in v)}/{len(v)}; 10 câu lớn nhất {100*sum(v[:10])/S:.0f}%')
    R=random.Random(0);B=sorted(100*sum(x[K] for x in b)/sum(x['cost'] for x in b) for b in(R.choices(X,k=len(X)) for _ in range(4000)));print(f'   CI95 theo câu [{B[100]:.1f};{B[3899]:.1f}]')
    for m in(5,10,24):
        ord_=sorted(X,key=lambda x:-x[K]);Y=ord_[m:];print(f'   độ nhạy: bỏ {m} câu lợi nhất -> {100*sum(x[K] for x in Y)/sum(x["cost"] for x in Y):.1f}%',end='')
    Y=[x for x in X if not x['mx']];print(f'\n   chỉ câu tự kết thúc ({len(Y)}): {100*sum(x[K] for x in Y)/sum(x["cost"] for x in Y):.1f}%; chỉ câu hết lượt: {100*sum(x[K] for x in X if x["mx"])/sum(x["cost"] for x in X if x["mx"]):.1f}%')
show('Oracle dừng khi đủ mảnh',"save");show('Trần 6 vòng','cap')
print('10 câu lợi nhất (oracle):')
for x in sorted(X,key=lambda x:-x['save'])[:10]:print('  ',x['id'],x['ty'],x['n'],'vòng, cắt được',x['rs'],'| hết lượt' if x['mx'] else '| tự kết thúc',A.get(x['id'],['']*4)[2:4],'| trần 6 lấy được',x['cap'],'/',x['save'],'| A,F',E[x['id']]['A']['strict'],E[x['id']]['F']['strict'])
