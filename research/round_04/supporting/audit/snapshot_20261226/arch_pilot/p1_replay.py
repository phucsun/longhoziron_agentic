"""P1 · Giao thức truyền bằng chứng. Giữ NGUYÊN kết quả agent đọc của E2, chỉ đổi cách trình bày cho bước trả lời cuối.
B0 finding gốc | B1 đã sửa lỗi "unknown" | Q bỏ trường answer | W tiêu đề + câu trước + câu trích | O cả đoạn nguồn của câu trích (không dùng nhãn vàng)
So đúng một can thiệp mỗi lần: Q−B1 (bỏ answer), W−Q và O−Q (mở nguồn). locate() dò theo từ, có thể mở nhầm đoạn.
Giới hạn: truy vấn đã cố định nên KHÔNG đo được tác động lên lượt sau."""
from common import *
sys.path.insert(0,P);os.chdir(os.path.dirname(os.path.abspath(__file__)))
E=[json.loads(l) for l in open(P+'/e2.jsonl')]
SRC={}
for s in('hqa','2wiki'):
    for r in json.load(open(f'{P}/data/{s}_100.json')): SRC[f"{s}-{r['index']}"]=[p.strip() for p in re.split(r'(?:^|\n)Document\s\d+:\s*',r['context'])][1:]
def locate(q,Ps):
    x=norm(q).split()
    if not x: return None
    b=max(range(len(Ps)),key=lambda i:len(set(x)&set(norm(Ps[i]).split())));return b if len(set(x)&set(norm(Ps[b]).split()))/len(set(x))>=.9 else None
def window(q,p):
    t,_,b=p.partition('\n');S=re.split(r'(?<=[.!?])\s*(?=[A-Z"“])',b);x=set(norm(q).split());f=lambda t:len(x&set(norm(t).split()))/max(1,len(set(norm(t).split())))
    I={i for i,t in enumerate(S) if f(t)>=.7} or {max(range(len(S)),key=lambda i:f(S[i]))};I|={i-1 for i in I if i};return f'[{t}] '+' '.join(S[i] for i in sorted(I))
def build(e,m):
    L=[]
    for r in e['A']['rounds']:
        for i,t in enumerate(r['raw']):
            if re.match(r'\W*unknown',t,re.I): continue
            d=parse_sub(t) or {};q=str(d.get('evidence') or '')
            if not q or (m=='B0' and f'agent_{i}' not in r['found']): continue
            j=locate(q,SRC[e['id']]);p=SRC[e['id']][j] if j is not None else None
            l={'Q':f'- quote: {q}','W':'- '+(window(q,p) if p else q),'O':'- '+(p.replace('\n',': ',1) if p else q)}.get(m,f"- quote: {q} | answer: {d.get('answer')}")
            if l not in L: L.append(l)
    return '\n'.join(L) or '(none)'
ASK='Answer the question using the evidence below. The evidence may be incomplete or partly irrelevant; still give the single most likely answer.\n\n# Evidence\n{}\n\n# Question\n{}\n\nReason in at most three sentences, then write the final answer inside <answer>your answer</answer>.'
M=('B0','B1','Q','W','O');out=[];
for n,e in enumerate(E):
    o=dict(id=e['id'])
    for m in M: ev=build(e,m);p=answer(chat(ASK.format(ev,e['q']),400));o[m]=dict(pred=p,s=int(sub_em(p,e['gold'])),c=int(strict(p,[e['gold'][0]]+[g for g in e['gold'][1:] if len(norm(g))>1])),len=len(ev))
    out.append(o)
    if n%20==0: print(n,len(E),flush=True)
json.dump(out,open('p1.json','w'),ensure_ascii=False)
for k in('s','c'):
    print({'s':'Sub_EM','c':'khớp chặt'}[k],{m:round(100*sum(o[m][k] for o in out)/len(out),1) for m in M});[print('  ',a,'−',b,boot([o[a][k]-o[b][k] for o in out])) for a,b in(('B1','B0'),('Q','B1'),('W','Q'),('O','Q'),('O','W'))]
print('ký tự TB',{m:round(sum(o[m]['len'] for o in out)/len(out)) for m in M})
