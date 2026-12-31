# HẬU KIỂM (không thuộc tiêu chí): vì sao reader sai? Cùng memory contract linkable B=180 của 16 câu tạm.
import json,cbe
from concurrent.futures import ThreadPoolExecutor
L=[json.loads(l) for l in open('interim16.jsonl')]
def fil(m,q):
    E=[tuple(x.split('|')) for x in m.split('\n') if x.count('|')==2]; s=[e for e in E if e[0] in q or e[2] in q]
    return cbe.S([e for e in E if e in cbe.comp(E,s[0])]) if s else m
def prose(m): # nhãn ghép -> câu
    o=[]
    for x in m.split('\n'):
        a,r,b=x.split('|'); t=a
        for p in r.split(' > '): t={'founded by':f'the founder of {t}','married to':f'the spouse of {t}','born in':f'the birthplace of {t}'}.get(p,f'({p}) of {t}')
        o.append(f'{t} is {b}.')
    return '\n'.join(o)
def go(r):
    q,m=r['q'],r['linkable|180|contract'][0]
    ok=lambda o:r['a'].lower()==o.lower().strip(' .')
    return ok(r['linkable|180|contract'][1]),ok(cbe.answer(q,fil(m,q))),ok(cbe.answer(q,prose(m)))
with ThreadPoolExecutor(1) as ex: R=list(ex.map(go,L))
print('gốc %d, chỉ thành phần chứa câu hỏi %d, viết thành câu %d, trên 16'%tuple(map(sum,zip(*R))))
