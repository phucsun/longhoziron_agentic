"""python diagnose.py out.jsonl : phân loại câu sai (tự động, cần đọc tay lại nhóm b)."""
import json,sys,random,re
from collections import Counter
from run import norm
E=[json.loads(l) for l in open(sys.argv[1],encoding='utf-8')];N=len(E);print('số câu',N,'| Sub_EM %.1f | khớp chặt %.1f'%tuple(100*sum(e[k] for e in E)/N for k in('sub_em','strict')))
print('trạng thái',dict(Counter(e['status'] for e in E)),'| kết quả bị chuỗi dừng "unknown" loại:',sum(r['cut'] for e in E for r in e['rounds']))
print('số lượt hỏi TB %.1f | số agent trả lời mỗi lượt %.1f'%(sum(len(e['rounds']) for e in E)/N,sum(len(r['found']) for e in E for r in e['rounds'])/max(1,sum(len(e['rounds']) for e in E))))
def got(e,h):
    """bằng chứng của bước h đã được trả về: đúng chunk, câu trích nằm trong đoạn vàng VÀ có đáp án của bước"""
    c=e['chunk_of'].get(str(h['doc']));T=norm(h['text'])
    for r in e['rounds']:
        f=r['found'].get(f'agent_{c}')
        if f and (q:=norm(f.get('evidence','')+'' )) and (q in T or T in q) and norm(h['a']) in q+' '+norm(f.get('answer','')): return True
    return False
if not E[0].get('hops'): sys.exit('(tập này không có nhãn từng bước, chỉ báo điểm)')
W=[];K=Counter()
for e in E:
    H=[got(e,h) for h in e['hops']]
    k='đúng' if e['strict'] else 'b: đủ mọi bằng chứng mà vẫn sai' if all(H) else "b': có bằng chứng bước cuối, thiếu bước khác" if H[-1] else 'a: thiếu bằng chứng bước cuối'
    K[k]+=1
    if k[0]=='b':W.append((k,e,H))
for k,v in K.most_common():print(f'{v:4d} {100*v/N:5.1f}%  {k}')
random.Random(0).shuffle(W)
with open(sys.argv[1]+'.review.md','w',encoding='utf-8') as g:
    for k,e,H in W[:40]:
        g.write(f"## {e['id']} [{k}]\nHỏi: {e['q']}\nVàng: {e['gold']}\nTrả lời: {e['pred']}\nBước: {[(h['q'],h['a'],x) for h,x in zip(e['hops'],H)]}\n")
        for r in e['rounds']:g.write(f"- Q: {r['q']}\n"+''.join(f"  - {a}: {f}\n" for a,f in r['found'].items()))
        g.write('Phán xét (gom sai / nhãn sai / khác): \n\n')
print('đã ghi',sys.argv[1]+'.review.md')
