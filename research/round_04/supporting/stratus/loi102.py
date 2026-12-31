"""Phân loại 102 ca sai: loại lỗi ở sự kiện lệch đầu tiên, và cờ có xuất hiện TẠI/TRƯỚC sự kiện đó không."""
import json,collections,exec13 as E,exec8 as X,exec9 as X9,exec11 as Y
D=[json.loads(l) for l in open('ep13_dev.jsonl')]
P=[z|dict(n=60) for z in map(json.loads,open(X.F)) if z['arm'] in('PROG','CODE') and z['khop']]+[z for z in map(json.loads,open(X9.F)) if z['arm'] in('PROG','PROG_H') and z.get('khop')];C=collections.Counter();N=lambda W:sorted(json.dumps(list(q)) for q in W);prog=collections.defaultdict(set)
for z in D:
    if z['ok']:continue
    q=P[z['prog']];w=X.world(q['seed']) if q['n']==60 else X9.world(q['seed'],q['n']);v=X.world(5000+z['v']);c=Y.code(q);g={};exec(c,g);s=X.copy.deepcopy(v['s0']);sk=[e['id'] for e in v['E'] if e['writer']=='agent']
    for i,e in enumerate(v['E']):
        if e['writer']=='agent':continue
        T=X.TRUE[e['writer']](s,e);G=T if e['writer']=='user' else g[e['writer']](X.copy.deepcopy(s),e)
        if N(G)!=N(T):break
        X.put(s,T)
    a={(x[0],x[1],x[2]):x[3] for x in map(tuple,G)};b={(x[0],x[1],x[2]):x[3] for x in map(tuple,T)};df=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]
    if e['writer']=='shop':k='nội dung nhánh chưa từng thấy (status backorder)' if any(x[2]=='status' for x in df) else 'ngưỡng chiết khấu'
    else:
        st=[s['item'][x[1]] for x in df]
        k='số học lá: làm tròn sai' if q['seed']==707 and not all(50<t['stock']<=60 for t in st) else 'ngưỡng tồn kho' if all(50<t['stock']<=60 for t in st) and q['seed'] not in(706,) else 'sai phụ thuộc/biểu thức lá (price thay cho cost)' if q['seed']==706 else 'khác'
    ci=Y.inst(c);o=Y.runs([dict(code=ci,s0=w['s0'],E=w['E'],skip=[],check=1,log=1),dict(code=ci,s0=v['s0'],E=v['E'][:i],skip=sk,check=0,log=1),dict(code=ci,s0=v['s0'],E=v['E'][:i+1],skip=sk,check=0,log=1)])
    f0,f1=(len(Y.flags(o[0]['log'],o[j]['log'])) for j in(1,2));C[k,'cờ tại đúng sự kiện' if f1>f0 else 'KHÔNG cờ tại sự kiện lệch'+(' (chỉ cờ do chỗ khác)' if f1 else ', chưa có cờ nào')]+=1;prog[k].add((z['prog'],q['seed']))
for k,n in sorted(C.items()):print(n,k)
for k,v in prog.items():print(k,'| chương trình',len(v),'| vết nguồn',len({x[1] for x in v}))
