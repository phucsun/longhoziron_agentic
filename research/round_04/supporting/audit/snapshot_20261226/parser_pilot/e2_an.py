import json,sys,random,re
from collections import Counter
from run import parse_sub,norm
E=[json.loads(l) for l in open(sys.argv[1] if len(sys.argv)>1 else 'e2.jsonl')]
def rawans(t): return (re.findall(r'<answer>(.*?)</answer>',t,re.S) or ['No answer found'])[-1].strip()
from run import strict
for e in E:  # thước đo chặt: chấm từ đáp án gốc, bỏ quy tắc phụ ** có nhìn nhãn
    G=[e['gold'][0]]+[g for g in e['gold'][1:] if len(norm(g))>1]
    for k in('A','F','G','GF'): e[k]['strict']=int(strict(rawans(e[k]['trace' if k=='A' else 'out']),G))
def wil(k,n,z=1.96):
    p=k/n;c=p+z*z/2/n;h=z*(p*(1-p)/n+z*z/4/n/n)**.5;d=1+z*z/n;return f'[{100*(c-h)/d:.0f}-{100*(c+h)/d:.0f}]'
def cl(e,m):
    if e['A'][m]: return '0 A đúng'
    if not e['G'][m]: return '1a F đúng, G sai' if e['F'][m] else '1b F và G sai'
    if e['F'][m]: return '2 điều khiển'
    return '3 thiếu bằng chứng' if e['GF'][m] else '4 nhiễu lấn át'
for s in('hqa','2wiki'):
    X=[e for e in E if e['set']==s];n=len(X)
    if not n: continue
    for m in('sub_em','strict'):
        print(s,m,'n',n,{k:round(100*sum(e[k][m] for e in X)/n,1) for k in('A','F','G','GF')},{k:f'{v} ({100*v/n:.0f}%) {wil(v,n)}' for k,v in sorted(Counter(cl(e,m) for e in X).items())})
    R=[r for e in X for r in e['A']['rounds']];cut=sum(1 for r in R for t in r['raw'] if re.search('[uU]nknown',t) and not re.match(r'\W*unknown',t,re.I) and 'evidence' in (parse_sub(t) or {}))
    print('  trạng thái',dict(Counter(e['A']['status'] for e in X)),'| lượt TB %.1f'%(len(R)/n),'| câu có hỏi lặp y nguyên',sum(len({r['q'] for r in e['A']['rounds']})<len(e['A']['rounds']) for e in X),'| finding hợp lệ bị chuỗi dừng loại',cut)
    print('  theo loại câu',{t:(sum(e['A']['sub_em'] for e in X if e['type']==t),c) for t,c in Counter(e['type'] for e in X).items()})

# Hồ sơ kiểm tay mọi câu A sai: đoạn vàng nào đã có trong raw / found
def ov(q,g):
    x=norm(q).split();y=set(norm(g).split());return bool(x) and sum(w in y for w in x)/len(x)>=.9
with open('e2_audit.md','w') as g:
    for e in E:
        if e['A']['sub_em'] and e['A']['strict']: continue
        g.write(f"## {e['id']} {e['type']} Sub_EM {e['A']['sub_em']} chặt {e['A']['strict']} [{cl(e,'strict')}] {e['A']['status']}\nHỏi: {e['q']}\nVàng: {e['gold'][:3]} | A: {e['A']['pred']} | F: {e['F']['pred']} | G: {e['G']['pred']} | GF: {e['GF']['pred']}\n")
        for p in e['gp']:
            f=any(ov(str(d.get('evidence','')),p) for r in e['A']['rounds'] for d in r['found'].values());w=any('evidence' in (d:=parse_sub(t) or {}) and ov(str(d['evidence']),p) for r in e['A']['rounds'] for t in r['raw'])
            g.write(f"- đoạn vàng [{p[:60]!r}] agent trích: {w}; tới agent chính: {f}\n")
        for r in e['A']['rounds']: g.write(f"  - Q: {r['q']}\n"+''.join(f"    - {k}: {d}\n" for k,d in r['found'].items()))
        g.write('Nguyên nhân (hỏi sai / đọc sót / bị lọc / suy luận / dừng / nhãn / chưa rõ):\n\n')
