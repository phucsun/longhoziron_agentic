"""Chỉ CPU: chi phí PARSER theo trace E2 nhánh A (token ước lượng = ký tự/3,75)."""
from common import *
from collections import Counter
import statistics as st
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
T=lambda s:len(s)/3.75;tot=Counter();rows=[];rep=Counter();skip=Counter();prev=Counter()
un=lambda t:bool(re.match(r'\W*unknown\W*$',t.strip(),re.I))
STOP=set('the a an of in on at to for and or is was were are who what when where which did does do by with from that this film director born birth death place date name song album country city year movie'.split())
for e in E:
    K=chunks(CT[e['id']],T,4096);W=[set(norm(k).split()) for k in K];seen={};c=Counter();hist=[[] for _ in K]
    df=Counter(w for s in W for w in s)
    for r in e['A']['rounds']:
        qw=set(norm(r['q']).split())-STOP
        for i,t in enumerate(r['raw']):
            c['đọc không cache']+=T(K[i])+400+T(r['q']);c['đọc có cache']+=(T(K[i])+400 if not hist[i] else 0)+T(r['q'])+20;c['sinh agent đọc']+=T(t);c['  sinh khi im lặng']+=T(t) if un(t) else 0
            d=parse_sub(t) if not un(t) else None;q=' '.join(norm(str((d or {}).get('evidence') or '')).split())
            if q:
                rep['câu trích']+=1;rep['trích lại đúng câu cũ']+=any(q in o or o in q for o in seen.get(i,[]));seen.setdefault(i,[]).append(q)
            # tín hiệu bỏ qua, chỉ dùng văn bản: không từ hiếm nào của truy vấn có trong chunk
            rare=[w for w in qw if len(w)>3];hit=sum(w in W[i] for w in rare)/max(1,len(rare));b='0' if hit==0 else '<50%' if hit<.5 else '>=50%'
            skip[b,'gọi']+=1;skip[b,'có bằng chứng']+=not un(t)
            if hist[i]: s=all(hist[i]);prev[s,'gọi']+=1;prev[s,'có']+=not un(t)
            hist[i].append(un(t))
        c['lead đọc findings']+=T(json.dumps(r['found'],ensure_ascii=False)) if r['found'] else 15
    c['lead sinh']+=T(e['A']['trace']);c['tài liệu']+=T(CT[e['id']]);tot+=c;rows.append((len(K),len(e['A']['rounds']),bool(e['A']['sub_em']),c['đọc không cache']/c['tài liệu'],c['đọc có cache']/c['tài liệu']))
n=len(E);print(n,'câu; trung bình token/câu:');[print(f'   {k}: {v/n:.0f}') for k,v in tot.items()]
print('đọc / độ dài tài liệu: không cache TB %.1f, trung vị %.1f; có cache TB %.2f'%(st.mean(r[3] for r in rows),st.median(r[3] for r in rows),st.mean(r[4] for r in rows)))
R=sorted(rows,key=lambda r:-r[1]);k=n//10;print(f'10% câu dài nhất chiếm {100*sum(r[1] for r in R[:k])/sum(r[1] for r in R):.0f}% truy vấn; truy vấn/câu đúng TB {st.mean(r[1] for r in rows if r[2]):.1f}, sai {st.mean(r[1] for r in rows if not r[2]):.1f}')
print(dict(rep));print('tỉ lệ từ của truy vấn có trong chunk:',{b:f"{skip[b,'có bằng chứng']}/{skip[b,'gọi']}" for b in('0','<50%','>=50%')})
print('chunk im lặng ở MỌI truy vấn trước:',f"{prev[True,'có']}/{prev[True,'gọi']} lần này có trả bằng chứng; chunk từng trả lời: {prev[False,'có']}/{prev[False,'gọi']}")
