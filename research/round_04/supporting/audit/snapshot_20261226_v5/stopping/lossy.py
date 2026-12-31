"""Mất dữ kiện do trích theo truy vấn: đoạn chứa đáp án ĐÃ có mảnh trong sổ nhưng chuỗi đáp án chưa từng tới lead. Và: 'còn đoạn điểm cao chưa mở' có báo được khả năng tìm thêm không? Nhãn vàng chỉ để chẩn đoán. Bỏ câu so sánh/yes-no."""
import json,re,random,os
from collections import Counter
from levels_lib import has,cmpq
import sys;sys.path[:0]=['../arch_pilot']
cw=os.getcwd()
import p8_closed as P8
os.chdir(cw)
from run import norm
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'../parser_pilot/data/{s}_100.json'))};strip=lambda p:re.sub(r'^Paragraph \d+: ','',p).strip()
E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};O=json.load(open('rounds.json'));C=Counter();ok=Counter();ex=[];D=[];rd=Counter()
for o in O:
    e=E[o['id']];ix=P8.IX(CT[o['id']]);P=[strip(b) for _,b in ix.fl];led=set();ev='';cm=cmpq(o,e);an={j for j in o['g'] if has(e['gold'],P[j])};G=set(o['g']);dry=0
    for t,r in enumerate(o['R']):
        S=ix(r['q']);m=max(S) or 1;hot={j for j in range(len(P)) if S[j]>=.7*m};n=set(r['led'])-led;reask=bool(hot&led) and not cm
        if reask and an&led and not has(e['gold'],ev):rd['hỏi lại khi đoạn đáp án đã có mảnh nhưng thiếu dữ kiện']+=1;rd['  trong đó vòng này lấy được dữ kiện']+=has(e['gold'],' '.join(str(v.get('evidence'))+' '+str(v.get('answer')) for v in e['A']['rounds'][t]['found'].values()));rd['  trong đó luật mở đoạn sẽ đưa đúng đoạn']+=bool(an&led&hot)
        led|=n;dry=0 if n else dry+1;ev+=' '.join(str(v.get('evidence'))+' '+str(v.get('answer')) for v in e['A']['rounds'][t]['found'].values())+' '
        if t+1<len(o['R']):lat=set().union(*[set(x['led']) for x in o['R'][t+1:]]);D.append(dict(id=o['id'],y=int(bool((lat&G)-led)),miss=not G<=led,dry=min(dry,4),t=min(t,10)/10,exh=int(not(hot-led)),nhot=len(hot-led)))
    if cm:C['bỏ (so sánh)']+=1;continue
    k='0 đoạn vàng không chứa chuỗi đáp án' if not an else '1 dữ kiện đã tới lead' if has(e['gold'],ev) else '2 CÓ mảnh của đoạn đáp án, THIẾU dữ kiện' if an&led else '3 chưa có mảnh nào của đoạn đáp án'
    C[k]+=1;ok[k,'A']+=o['strict'];ok[k,'F']+=e['F']['strict'];ok[k,'G']+=e['G']['strict'];ok[k,'GF']+=e['GF']['strict']
print('Trạng thái cuối của các câu không phải so sánh:')
for k,v in sorted(C.items()):print(f'  {k:46s} {v} câu | đúng: PARSER {ok[k,"A"]}, ép trả lời từ mảnh (F) {ok[k,"F"]}, cho đoạn vàng (G) {ok[k,"G"]}, cả hai (GF) {ok[k,"GF"]}')
print('Theo vòng:',dict(rd))
def auc(p,y):A=[a for a,b in zip(p,y) if b];N=[a for a,b in zip(p,y) if not b];return sum((a>b)+.5*(a==b) for a in A for b in N)/len(A)/len(N)
for nm,X in(('mọi trạng thái',D),('còn thiếu đoạn vàng',[x for x in D if x['miss']])):
    print(f'\n{nm} ({len(X)}): còn nhận thêm đoạn vàng, theo số vòng hụt và "hết đoạn điểm cao chưa có trong sổ"')
    for d in range(5):print(f'  hụt {d}{"+" if d==4 else " "}',' | '.join(f'{"hết" if q else "còn"}: {sum(x["y"] for x in Z)}/{len(Z)}={100*sum(x["y"] for x in Z)/max(1,len(Z)):.0f}%' for q in(0,1) for Z in[[x for x in X if x['dry']==d and x['exh']==q]]))
    for q in('exh','dry'):print('  AUC riêng',q,'%.3f'%auc([-x[q] for x in X],[x['y'] for x in X]))
