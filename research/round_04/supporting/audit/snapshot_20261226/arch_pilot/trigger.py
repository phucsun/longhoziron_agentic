"""Chỉ CPU, chỉ đọc trace E2 nhánh A. Tín hiệu mơ hồ sinh NGOÀI agent đọc: trong chunk có >=2 tiêu đề khác nhau cùng khớp một tên nhắc trong truy vấn.
Không dùng nhãn vàng để bật; nhãn chỉ dùng để đếm sau. 45 câu đầu đã đọc khi lập giả thuyết nên báo riêng."""
from common import *
from collections import Counter
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
nz=lambda t:' '+norm(re.sub(r'\([^)]*\)','',t)).strip()+' '
ST=set('film album song the of and in who what when where which director is was band movie book'.split())
def fire(q,titles):
    """tên nhắc = tiêu đề (bỏ ngoặc) nằm trọn trong truy vấn; đối thủ = tiêu đề khác chứa trọn tên đó hoặc trùng tên"""
    Q=' '+norm(q)+' ';T=[(t,nz(t)) for t in titles];o=[]
    for t,x in T:
        w=x.split()
        if len(x)<6 or all(a in ST for a in w) or x not in Q: continue
        riv={u for u,y in T if u!=t and x in y}
        if riv: o.append((t,sorted(riv)))
    return o
def titles(k): return list(dict.fromkeys(re.findall(r'(?:^|\n)Paragraph \d+: (.*)',k)))
for name,X in(('45 câu đầu',E[:45]),('câu 46 trở đi',E[45:])):
    c=Counter();ids=[]
    for e in X:
        K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);T=[titles(k) for k in K];any_=0;glob=0
        for r in e['A']['rounds']:
            for i,t in enumerate(r['raw']):
                c['gọi']+=1;f=fire(r['q'],T[i]);c['gọi có báo']+=bool(f)
                if f:
                    any_=1;c['báo mà agent trả unknown']+=bool(re.match(r'\W*unknown',t,re.I))
                    hidden=[u for a,rv in f for u in [a]+rv if nz(u).strip() and norm(u) not in norm(t)];c['báo và có tên không xuất hiện trong phản hồi']+=bool(hidden)
            glob|=bool(fire(r['q'],sum(T,[])))
        c['câu']+=1;c['câu có báo trong chunk']+=any_;c['câu có báo toàn tài liệu']+=glob;c['câu báo mà A sai']+=any_ and not e['A']['sub_em'];c['câu A sai']+=not e['A']['sub_em']
        if any_: ids.append(e['id'])
    print(name,dict(c));print('  ',ids)
