"""Can thiệp nhỏ, thăm dò; chạy SAU P4. Thay đúng một thành phần mỗi lần, temperature 0.
M1 (agent đọc, ca 2184 và 10937): 2x2 truy vấn của lead / một quan hệ x prompt gốc / liệt kê, cùng 1024 token.
   Cả bốn ô hỏng CHƯA chứng minh giới hạn năng lực, chỉ loại hai can thiệp này.
M2 (khâu chuyển): MỌI câu trong 100 câu đầu có câu trích tới lead không mang tên chủ thể. Trả lời một lượt từ findings: nguyên bản / gắn tiêu đề nguồn / gắn nhãn trung tính cùng độ dài.
   Báo thắng, thua cả hai chiều. Không dùng để tuyên bố hiệu quả."""
from common import *
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('p4_setreader.py').read();exec(s[s.index("L='''"):s.index('def items')])
E=[json.loads(l) for l in open(P+'/e2.jsonl')][:100];ID={e['id']:e for e in E}
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
KS=lambda i:chunks(CT[i],lambda s:len(s)/3.75,4096)
CASES=[('2wiki-2184','Duke Alexander of Württemberg','Duke Alexander','Who was the mother of Duke Alexander of Württemberg?','Henriette'),
       ('2wiki-10937','Wild Geese (film)','Wild Geese','Who directed the film Wild Geese (film)?','Goldstone')]   # bỏ 4543, 7206: đoạn vàng không xác nhận đáp án
print('== M1: 2x2 truy vấn x giao thức, cùng 1024 token, đích phải nằm trong câu trích')
Qt=lambda t:' '.join(re.findall(r'"(?:evidence|quote)"\s*:\s*"((?:[^"\\]|\\.)*)',t)).lower()
for i,ti,nm,one,tg in CASES:
    e=ID[i];gp=next(p for p in e['gp'] if p.startswith(ti));k=next(k for k in KS(i) if gp in k)
    Q=[q for q in dict.fromkeys(r['q'] for r in e['A']['rounds'] if nm.lower() in r['q'].lower()) if tg.lower() not in q.lower()]
    f={'gốc':lambda q:gen(sub_prompt(k,q),1024),'liệt kê':lambda q:chat(L.format(c=k,q=q),1024)}
    print(i,'| đích trong đoạn vàng',tg in gp,'|',{(p,n):[int(tg.lower() in Qt(g(q))) for q in qs] for p,g in f.items() for n,qs in(('truy vấn lead',Q),('một quan hệ',[one]))},flush=True)
print('== M2')
ASK='Answer the question using the evidence below. The evidence may be incomplete or partly irrelevant; still give the single most likely answer.\n\n# Evidence\n{}\n\n# Question\n{}\n\nReason in at most three sentences, then write the final answer inside <answer>your answer</answer>.'
nz=lambda t:set(norm(re.sub(r'\([^)]*\)','',t)).split());out=[]
for e in E:
    K=KS(e['id']);l={'gốc':[],'chủ thể':[],'trung tính':[]};n=0;seen=set()
    for r in e['A']['rounds']:
        for a,d in r['found'].items():
            ev=str(d.get('evidence') or '');ps=paras(ev,K[int(a.split('_')[1])]);w=set(norm(ev).split());t=[p.split('\n')[0] for p in ps];miss=[x for x in t if not nz(x)&w];n+=bool(miss)
            key=(a,r['q'],ev,str(d.get('answer')))      # khử trùng chung cho mọi nhánh: cùng số dòng
            if key in seen: continue
            seen.add(key)
            for m in l:
                pre='' if not miss else {'gốc':'','chủ thể':f"[passage about: {'; '.join(miss)}] ",'trung tính':'[passage from: '+' '.join(['document']*max(1,len(' '.join(miss).split())))+'] '}[m]
                x=f"- ({a}) query: {r['q']} | quote: {pre}{ev} | answer: {d.get('answer')}"
                l[m].append(x)
    if not n: continue
    R={m:answer(chat(ASK.format('\n'.join(v),e['q']),400)) for m,v in l.items()};o={m:int(sub_em(x,e['gold'])) for m,x in R.items()};o['strict']={m:int(strict(x,e['gold'])) for m,x in R.items()};o['pred']=R;out.append(dict(id=e['id'],n=n,A=e['A']['sub_em'],**o));print(out[-1],flush=True)
json.dump(out,open('micro.json','w'),ensure_ascii=False)
for b in('gốc','trung tính'): print('strict: chủ thể −',b,boot([o['strict']['chủ thể']-o['strict'][b] for o in out]));print('chủ thể −',b,boot([o['chủ thể']-o[b] for o in out]),'n',len(out))
