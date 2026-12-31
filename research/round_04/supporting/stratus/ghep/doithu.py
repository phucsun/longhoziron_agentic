"""Lợi thế của 'một chương trình sửa dần' đến từ đâu? (không gọi model) Chấm từng bản mã đã lưu trên cả 20 vết:
bản gốc chỉ thấy lịch sử; bản sau vết 0; bản cuối. Tách ca khớp vết / không khớp vết. python3 ghep/doithu.py"""
import sys,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cham as C
from cham import E,M,J,fl,H
Z=collections.defaultdict(dict)
for z in map(json.loads,open(C.HERE+'/noi_ct_dev.jsonl')):Z[z['seed']][z['v']]=z
G={z['seed']:M.Y.code(z) for z in map(json.loads,open(C.HERE+'/ct_dev.jsonl')) if z['k']==0};T=collections.defaultdict(lambda:[0]*7)
for s in Z:
    vs=[J(E.nw(M.rules(s)[0],10000+j)) for j in range(20)]
    for n,c in(('gốc: chỉ thấy lịch sử',G[s]),('sau khi sửa ở vết 0',Z[s][0]['code']),('bản cuối, sau 20 vết',Z[s][19]['code'])):
        for j,(v,r) in enumerate(zip(vs,C.cts([dict(code=c,s0=v['s0'],E=v['E']) for v in vs]))):
            if n[0]=='s' and j==0:continue
            cur,rt=fl(v['st']),fl(v['rt']);o=fl(r['r']) if r['r'] else cur;e=H(o,rt);q=T[n];k=0 if r['bad']==0 else 3;q[k]+=1;q[k+1]+=e;q[k+2]+=e>0;q[6]+=H(cur,rt)
for n,q in T.items():print(f"{n:26s} gỡ {100*(1-(q[1]+q[4])/q[6]):.1f}% | khớp vết: {q[0]} ca, {q[1]} ô sai, {q[2]} ca sai (IM LẶNG) | không khớp vết: {q[3]} ca, {q[4]} ô sai, {q[5]} ca sai")
a=[(s,j) for s in Z for j in Z[s] if Z[s][j]['goi']];print('vết phải sửa:',len(a),'| vết đầu:',sum(j==0 for _,j in a),'/',len(Z),'| 5 vết cuối:',sum(j>=15 for _,j in a))
