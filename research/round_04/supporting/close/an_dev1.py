"""Phân tích DEV-1. python3 an_dev1.py [THƯ MỤC]"""
import json,sys,random,re
from collections import Counter
sys.path[:0]=['../actions','../parser_pilot']
from run import norm
A=['B1F','T5','T5-check','T5-ans','T5-link']
def f1(p,G):
    def g(a):
        x,y=norm(p).split(),norm(a).split();k=sum((Counter(x)&Counter(y)).values());return 0 if not k else 2*k/(len(x)+len(y))
    return max(map(g,G))
def ci(d,seed=0):r=random.Random(seed);n=len(d);z=sorted(100*sum(r.choices(d,k=n))/n for _ in range(4000));return 100*sum(d)/n,z[100],z[-101]
def cover(x,r,ix):   # đoạn vàng còn thiếu NGAY TRƯỚC lượt xem lại (không dùng sổ cuối: thông tin tương lai) và số được đưa ra
    g=x['looked']
    if not g:return 0,0
    num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=set().union(set(),*[z['new'] for z in x['rounds'][:g['at']]]);mi={num.index(int(h['doc'])) for h in r['hops']}-S;return len(mi&set(g['shown'])),len(mi)
def route(m):   # m: chênh điểm phần trăm
    o=['ĐƯA T5-ans VÀO ST-2' if m['ans-T5']>=4 and m['ans-check']>=2 else 'DỪNG hướng xem trước khi nhận' if m['ans-T5']<=0 else 'KHÔNG đưa vào ST-2, chỉ mổ lỗi'];o.append('GIỮ link' if m['link-ans']>=4 else 'BỎ link, dùng BM25');o.append('trần 5 quá chặt, đặt lại trên diag' if m['B1F-T5']>=4 else 'giữ trần 5');return o
def main(d='.'):
    X={a:{(x:=json.loads(l))['id']:x for l in open(f'{d}/dev1_{a}.jsonl')} for a in A};D={r['id']:r for r in json.load(open('../parser_pilot/data/musique16k_diag.json'))};I=list(D)
    pf=lambda a,i,n:[(r['q'],r['found']) for r in X[a][i]['rounds']][:n];same=min(sum(pf(a,i,len(X['T5'][i]['rounds']))==pf('T5',i,99) for i in I if i in X[a] and i in X['T5']) for a in A);dup=any(sum(1 for _ in open(f'{d}/dev1_{a}.jsonl'))!=len(X[a]) for a in A);ok=not dup and all(set(X[a])==set(I) for a in A) and same>=95 and all(sum(x['status']=='context_full' for x in X[a].values())<=5 for a in A)
    print('HỢP LỆ' if ok else 'KHÔNG HỢP LỆ',{a:len(X[a]) for a in A},'phần đầu trùng',same)
    if not all(set(X[a])==set(I) for a in A):return
    for a in A:
        U=Counter()
        for x in X[a].values():U.update(x['use'])
        lk=[x for x in X[a].values() if x['looked']];print(f"{a:9s} strict {sum(x['strict'] for x in X[a].values())} F1 {sum(f1(X[a][i]['pred'],D[i]['answers']) for i in I):.1f} | vòng {sum(len(x['rounds']) for x in X[a].values())} đọc {U['read_n']} | nghìn token vào {sum(v for k,v in U.items() if k.endswith('_in'))/1e3:.0f} ra {sum(v for k,v in U.items() if k.endswith('_out'))/1e3:.0f} | hết lượt {sum(x['status']!='answered' for x in X[a].values())} | xem lại {len(lk)}, đổi đáp án {sum(norm(x['looked']['first'])!=norm(x['pred']) for x in lk if x['looked']['first'])}, xem khi hết lượt {sum(x['looked']['first'] is None for x in lk)}")
    import loop as L;IX={i:L.IX(D[i]['context']) for i in I}
    for a in A[2:]:z=[cover(X[a][i],D[i],IX[i]) for i in I];print(a,'đoạn vàng thiếu lúc xem lại được đưa ra',sum(p for p,_ in z),'/',sum(q for _,q in z))
    m={}
    for n,a,b in(('ans-T5','T5-ans','T5'),('ans-check','T5-ans','T5-check'),('check-T5','T5-check','T5'),('link-ans','T5-link','T5-ans'),('B1F-T5','B1F','T5')):
        d=[X[a][i]['strict']-X[b][i]['strict'] for i in I];c=ci(d);m[n]=c[0];g=ci([f1(X[a][i]['pred'],D[i]['answers'])-f1(X[b][i]['pred'],D[i]['answers']) for i in I]);print(f'{n:10s} strict {c[0]:+.1f} [{c[1]:+.1f};{c[2]:+.1f}] sửa {sum(z>0 for z in d)} hỏng {sum(z<0 for z in d)} | F1 {g[0]:+.1f} [{g[1]:+.1f};{g[2]:+.1f}]')
    print('ĐƯỜNG ĐI:',route(m) if ok else 'không kết luận')
if __name__=='__main__':main(*sys.argv[1:])
