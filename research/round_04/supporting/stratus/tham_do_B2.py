"""THĂM DÒ (không khoá trước): chứng chỉ biên có báo trước lỗi khi mang chương trình sang vết mới không? python3 tham_do_B2.py PHAN TONG"""
import sys,json,collections
import exec8 as X,exec9 as X9,exec11 as Y
p,n=int(sys.argv[1]),int(sys.argv[2]);Z=[z|dict(n=60) for z in map(json.loads,open(X.F)) if z['arm'] in('PROG','CODE') and z['khop']]+[z for z in map(json.loads,open(X9.F)) if z['arm'] in('PROG','PROG_H') and z.get('khop')]
new=[X.world(s) for s in range(5000,5020)]
for i,z in enumerate(Z):
    if i%n!=p:continue
    w=X.world(z['seed']) if z['n']==60 else X9.world(z['seed'],z['n']);c=Y.inst(Y.code(z));O=Y.runs([dict(code=c,s0=w['s0'],E=w['E'],skip=[],check=1,log=1)]+[dict(code=c,s0=v['s0'],E=v['E'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'],check=0,log=1) for v in new])
    for v,o in zip(new,O[1:]):
        ok=o['s']==json.loads(json.dumps(v['rt']));print(json.dumps([i,z['n'],z['arm'],ok,len(Y.flags(O[0]['log'],o['log']))]))
