"""Phân tích DEV-2. python3 an_dev2.py [thư mục DEV-1] [thư mục DEV-2]"""
import json,sys,random,re
from collections import Counter
sys.path[:0]=['../actions','../close']
import loop as L
from run import norm,strict
from an_dev1 import f1,ci,cover
A1=['B1F','T5','T5-check','T5-ans'];A2=['T5-src','T5-ent','T5-last','T5-orac'];CMP=[('suy luận thêm','T5-check','T5'),('nguyên văn nguồn đã có','T5-src','T5-check'),('truy hồi thêm','T5-ans','T5-check'),('NHẮM ĐÍCH','T5-ent','T5-ans'),('xoay vòng','T5-ent','T5-last'),('last so ans','T5-last','T5-ans'),('ent so check','T5-ent','T5-check'),('ent so T5','T5-ent','T5'),('TRẦN đúng nguồn','T5-orac','T5-check'),('thêm vòng','B1F','T5')]
def policy(x,k,ix):   # R0 nhận mới; R1 đáp án mới có trong đoạn vừa xem, câu trích hoặc trường answer; R1s chỉ trong MỘT đoạn hoặc MỘT câu trích
    g=x['looked']
    if k==0 or not g or not g['first'] or norm(g['first'])==norm(x['pred']):return x['pred']
    F=[d for r in x['rounds'] for d in r['found'].values()];src=[ix.n[j] for j in g['shown']]+[norm(str(d.get('evidence') or '')) for d in F]+([norm(str(d.get('answer') or '')) for d in F] if k==1 else [])
    return x['pred'] if any(f' {norm(x["pred"])} ' in f' {t} ' for t in src) else g['first']
def route(m,cov):   # cov: % đoạn vàng thiếu được đưa ra; hai quy tắc trái nhau thì báo XUNG ĐỘT, không tự chọn
    o=[];go=m['NHẮM ĐÍCH']>=4 and m['ent so check']>=4;no=m['TRẦN đúng nguồn']<4;up=cov['T5-ent']>cov['T5-ans']
    if go and (no or not up):return ['XUNG ĐỘT: ent có điểm nhưng trần thấp hoặc độ phủ không hơn; không kết luận, mổ lỗi']
    if no:o.append('đưa đúng nguồn không đủ: ưu tiên bước sửa đáp án')
    if go:o.append('ĐƯA nhắm đích VÀO ST-2'+(' (bản đơn giản T5-last)' if m['xoay vòng']<2 else ' (T5-ent)'))
    elif not up:o.append('LOẠI nhắm đích: độ phủ thật không hơn')
    else:o.append('CHƯA LOẠI nhắm đích: phủ hơn nhưng chưa thành điểm, mổ lỗi')
    return o
def main(d1='../close',d2='.'):
    D={r['id']:r for r in json.load(open('../parser_pilot/data/musique16k_diag.json'))};I=list(D);X={a:{(x:=json.loads(l))['id']:x for l in open(f'{d}/{p}_{a}.jsonl')} for d,p,Z in((d1,'dev1',A1),(d2,'dev2',A2)) for a in Z}
    if not all(set(X[a])==set(I) for a in X):print('KHÔNG HỢP LỆ',{a:len(X[a]) for a in X});return
    IX={i:L.IX(D[i]['context']) for i in I};pf=lambda a,i,n:[(r['q'],r['found']) for r in X[a][i]['rounds']][:n];pre={a:sum(pf(a,i,len(X['T5'][i]['rounds']))==pf('T5',i,99) for i in I) for a in X};dup=any(sum(1 for _ in open(f'{d}/{p}_{a}.jsonl'))!=100 for d,p,Z in((d1,'dev1',A1),(d2,'dev2',A2)) for a in Z);bad={a:sum(bool(X[a][i].get('chk')) and X[a][i]['chk']['states'] is None for i in I) for a in A2};lk={(x:=json.loads(l))['id']:x for l in open(f'{d1}/dev1_T5-link.jsonl')};full=max(sum(x['status']=='context_full' for x in Z.values()) for Z in list(X.values())+[lk]);ok=not dup and sum(1 for _ in open(f'{d1}/dev1_T5-link.jsonl'))==100 and min(pre.values())>=95 and set(lk)==set(I) and full<=5
    print('HỢP LỆ' if ok else 'KHÔNG HỢP LỆ','| phần đầu trùng',pre,'| không đọc được mắt xích',bad)
    cov={}
    for a in X:
        t=Counter(('Đ' if X['T5'][i]['strict'] else 'S')+'→'+('Đ' if X[a][i]['strict'] else 'S') for i in I);tok=sum(v for i in I for k,v in X[a][i]['use'].items() if k.endswith(('_in','_out')));_=0
        hit,n=(sum(z) for z in zip(*[cover(X[a][i],D[i],IX[i]) for i in I]))
        cov[a]=100*hit/max(1,n)
        print(f"{a:9s} strict {sum(x['strict'] for x in X[a].values()):3d} F1 {sum(f1(X[a][i]['pred'],D[i]['answers']) for i in I):.1f} | Đ→Đ {t['Đ→Đ']} Đ→S {t['Đ→S']} S→Đ {t['S→Đ']} S→S {t['S→S']} | {tok/1e3:.0f} nghìn token | đoạn vàng thiếu được đưa ra {hit}/{n}")
    m={}
    for n,a,b in CMP:c=ci([X[a][i]['strict']-X[b][i]['strict'] for i in I]);m[n]=c[0];print(f'{n:28s} {a} − {b}: {c[0]:+.1f} [{c[1]:+.1f};{c[2]:+.1f}]')
    for a in ['T5-check','T5-ans']+A2:print(a,'chính sách sửa:',' · '.join(f"{('R0','R1','R1s')[k]} {sum(strict(policy(X[a][i],k,IX[i]),D[i]['answers']) for i in I)}" for k in range(3)))
    e=Counter(('Đ' if X['T5-ans'][i]['strict'] else 'S')+'→'+('Đ' if X['T5-ent'][i]['strict'] else 'S') for i in I);print('ent so ans trực tiếp:',dict(e))
    print('ĐƯỜNG ĐI:',route(m,cov) if ok else 'không kết luận')
if __name__=='__main__':main(*sys.argv[1:])
