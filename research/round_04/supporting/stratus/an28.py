"""Nguyên nhân vi phạm bất biến của đề xuất ở EXEC-26 (sau khoá, chẩn đoán). python3 an28.py TT24 TT25 ra.jsonl"""
import sys,glob,json,collections,random,an25 as A
from an27 import K
N='∅';p='TRỘI, nhóm đọc-ghi (đề xuất)';R=[json.loads(l) for l in open(sys.argv[3])];W={(r['seed'],r['v']) for r in R if r['m'][p]['inv']};print('ca vi phạm:',sorted(W))
Z={};
for g in glob.glob(sys.argv[1]+'*.pkl'):
    for d in A.load(g):
        if (d['seed'],d['v']) in W:Z[d['seed'],d['v']]=d
def loai(s,s0,E):
    o=[]
    for k,x in s['ord'].items():
        if len(x)!=4:o.append(('đơn thiếu trường',k,x))
        if x.get('status')!='ok' and x.get('total',0)!=0:o.append(('đơn không ok mà total khác 0',k,x))
    for k,x in s['po'].items():
        if len(x)!=2:o.append(('phiếu nhập thiếu trường',k,x))
    return o
for g in glob.glob(sys.argv[2]+'*.pkl'):
    for d in A.load(g):
        q=(d['seed'],d['v'])
        if q not in W:continue
        out,Y,cur,rt=K.case(Z[q],d,random.Random(0));o={k:v for k,v in out[p][0].items() if v!=N};s=K.st(o);L=loai(s,d['s0'],d['E'])
        vY=sum(K.Q.inv(K.st({k:v for k,v in y.items() if v!=N and v!='\u22a4'}),d['s0'],d['E'])>0 for y in Y if '\u22a4' not in y.values())
        print(q,K.M.rules(q[0])[1],'inv',K.Q.inv(s,d['s0'],d['E']),'| ngoài tồn kho:',L[:3],'| thế giới mẫu tự vi phạm:',vY,'/',len(Y))
        for k in sorted(set(o)|set(rt)|set(cur)):
            if o.get(k,N)!=rt.get(k,N) and o.get(k,N)!=cur.get(k,N):
                print('    ô sửa sai',k,'cur',cur.get(k,N),'ghi',o.get(k,N),'đúng',rt.get(k,N),'| V:',collections.Counter(str(y.get(k,N)) for y in Y).most_common(3))
