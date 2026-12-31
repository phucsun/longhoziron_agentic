"""Phân tích DEV-2. python3 an_dev2.py [thư mục DEV-1] [thư mục DEV-2]"""
import json,sys,random,re
from collections import Counter
sys.path[:0]=['../actions','../close']
import loop as L
from run import norm,strict
from an_dev1 import f1,ci
A1=['B1F','T5','T5-check','T5-ans'];A2=['T5-src','V-state','V-gen','V-tgt'];CMP=[('suy luận thêm','T5-check','T5'),('nguyên văn nguồn đã có','T5-src','T5-check'),('truy hồi thêm','T5-ans','T5-check'),('trạng thái (không đoạn)','V-state','T5-check'),('trạng thái (có đoạn)','V-gen','T5-ans'),('truy hồi khi có trạng thái','V-gen','V-state'),('NHẮM ĐÍCH','V-tgt','V-gen'),('V-tgt so check','V-tgt','T5-check'),('V-tgt so T5','V-tgt','T5'),('thêm vòng','B1F','T5')]
def policy(x,k,ix):   # R0..R3; chỉ áp cho câu có lượt xem lại
    g=x['looked']
    if not g or not g['first'] or norm(g['first'])==norm(x['pred']) or k==0:return x['pred']
    src=' '.join(ix.n[j] for j in g['shown'])+' '+norm(' '.join(str(d.get('evidence') or '')+' '+str(d.get('answer') or '') for r in x['rounds'] for d in r['found'].values()))
    lit=f' {norm(x["pred"])} ' in f' {src} ';S=(g.get('chk') or {}).get('states');weak=S is None or any(s['state']!='VERIFIED' for s in S)
    return x['pred'] if (lit if k==1 else weak if k==2 else lit and weak) else g['first']
def route(m):
    o=[]
    if m['NHẮM ĐÍCH']>=4 and m['V-tgt so check']>=4:o.append('ĐƯA V-tgt VÀO ST-2')
    if m['trạng thái (không đoạn)']>=4 and m['truy hồi khi có trạng thái']<2:o.append('lợi ích từ suy luận có cấu trúc, chưa nói được truy hồi có ích')
    if m['NHẮM ĐÍCH']<4:o.append('CHƯA LOẠI: định vị a→d; cân nhắc nhánh oracle')
    return o
def main(d1='../close',d2='.'):
    D={r['id']:r for r in json.load(open('../parser_pilot/data/musique16k_diag.json'))};I=list(D);X={a:{(x:=json.loads(l))['id']:x for l in open(f'{d}/{p}_{a}.jsonl')} for d,p,Z in((d1,'dev1',A1),(d2,'dev2',A2)) for a in Z}
    if not all(set(X[a])==set(I) for a in X):print('KHÔNG HỢP LỆ',{a:len(X[a]) for a in X});return
    IX={i:L.IX(D[i]['context']) for i in I};pre={a:sum([r['q'] for r in X[a][i]['rounds']][:len(X['T5'][i]['rounds'])]==[r['q'] for r in X['T5'][i]['rounds']] for i in I) for a in X};bad={a:sum(bool(X[a][i].get('chk')) and X[a][i]['chk']['states'] is None for i in I) for a in A2};ok=min(pre.values())>=95 and max(bad.values())<=10
    print('HỢP LỆ' if ok else 'KHÔNG HỢP LỆ','| phần đầu trùng',pre,'| không đọc được mắt xích',bad)
    for a in X:
        t=Counter(('Đ' if X['T5'][i]['strict'] else 'S')+'→'+('Đ' if X[a][i]['strict'] else 'S') for i in I);tok=sum(v for i in I for k,v in X[a][i]['use'].items() if k.endswith(('_in','_out')));hit=n=0
        for i in I:   # đoạn vàng còn thiếu lúc xem lại có được đưa ra không
            ix=IX[i];num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];mi={num.index(int(h['doc'])) for h in D[i]['hops']}-set(X[a][i]['ledger'])
            if mi and a not in('T5','B1F'):n+=len(mi);hit+=len(mi&set(X[a][i]['opened']))
        print(f"{a:9s} strict {sum(x['strict'] for x in X[a].values()):3d} F1 {sum(f1(X[a][i]['pred'],D[i]['answers']) for i in I):.1f} | Đ→Đ {t['Đ→Đ']} Đ→S {t['Đ→S']} S→Đ {t['S→Đ']} S→S {t['S→S']} | {tok/1e3:.0f} nghìn token | đoạn vàng thiếu được đưa ra {hit}/{n}")
    m={}
    for n,a,b in CMP:c=ci([X[a][i]['strict']-X[b][i]['strict'] for i in I]);m[n]=c[0];print(f'{n:28s} {a} − {b}: {c[0]:+.1f} [{c[1]:+.1f};{c[2]:+.1f}]')
    for a in ['T5-check','T5-ans']+A2:print(a,'chính sách sửa:',' · '.join(f"R{k} {sum(strict(policy(X[a][i],k,IX[i]),D[i]['answers']) for i in I)}" for k in range(4)))
    for a in A2[1:]:print(a,'trạng thái:',dict(Counter(s['state'] for i in I for s in (X[a][i].get('chk') or {}).get('states') or [])))
    print('ĐƯỜNG ĐI:',route(m) if ok else 'không kết luận')
if __name__=='__main__':main(*sys.argv[1:])
