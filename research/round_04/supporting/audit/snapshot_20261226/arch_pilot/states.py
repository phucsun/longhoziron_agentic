"""Chỉ CPU, trace E2 nhánh A. Lead thấy gì khi agent im lặng? Mỗi (truy vấn, chunk) xếp vào một trạng thái QUAN SÁT ĐƯỢC từ phản hồi thô,
rồi xem lead nhận tín hiệu nào. Nhãn vàng chỉ dùng để đếm sau, không phải để kết luận nguyên nhân."""
from common import *
from collections import Counter
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
nz=lambda t:' '+norm(re.sub(r'\([^)]*\)','',t)).strip()+' '
c=Counter();g=Counter();q=Counter();ex={};em=Counter()
for e in E:
    K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);GP=[p.strip() for p in e['gp']]
    for r in e['A']['rounds']:
        st=[]
        for i,t in enumerate(r['raw']):
            d=parse_sub(t);ev=str((d or {}).get('evidence') or '').strip() if isinstance(d,dict) else ''
            pure=bool(re.match(r'\W*unknown\W*$',t.strip(),re.I));unk='unknown' in t.lower()
            hasg=[p for p in GP if p in K[i]];named=[p for p in hasg if len(nz(p.split('\n')[0]))>5 and nz(p.split('\n')[0]) in nz(r['q'])]
            if pure: k='U thuần, chunk có đoạn vàng mà truy vấn gọi đúng tên' if named else 'U thuần, chunk có đoạn vàng khác' if hasg else 'U thuần, chunk không có đoạn vàng'
            elif unk and ev and not re.match(r'\W*(unknown|none|n/a)?\W*$',ev,re.I): k='có câu trích + answer Unknown (một phần)'
            elif unk: k='Unknown kèm lời giải thích'
            elif not d: k='lỗi parse'
            else: k='trả lời'
            st.append(k);c[k]+=1
            if k.startswith('có câu trích'): g['trích từ đoạn vàng']+=any(p in GP for p in paras(ev,K[i]))
            if k=='U thuần, chunk có đoạn vàng mà truy vấn gọi đúng tên' or k=='Unknown kèm lời giải thích': ex.setdefault(k,[]).append((e['id'],i,r['q'][:110],[p.split('\n')[0] for p in named],t[:160].replace('\n',' ')))
        if not r['found']: em[' + '.join(sorted({('một phần' if 'một phần' in k else 'gọi đúng tên' if 'gọi đúng tên' in k else 'lời giải thích' if 'giải thích' in k else 'parse' if 'parse' in k else 'U thuần') for k in st}))]+=1
print(len(E),'câu |',sum(c.values()),'phản hồi');[print('  ',v,k) for k,v in c.most_common()];print('  ',dict(g));print('lead nhận "No agents found": ',sum(em.values()),dict(em))
for k,v in ex.items():
    print('##',k,len(v));[print('   ',x) for x in v[::max(1,len(v)//9)][:9]]
