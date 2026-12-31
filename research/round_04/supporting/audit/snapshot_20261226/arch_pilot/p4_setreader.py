"""P4 · Agent đọc có giấu sự mơ hồ không? Hỏi lại ĐÚNG các cặp (truy vấn, chunk) của E2 bằng prompt trả DANH SÁCH mọi đối tượng khớp.
So với bản gốc đã sửa lỗi (B1) trên cùng truy vấn: tỉ lệ đoạn vàng tới được agent chính, số mục nhiễu, số ký tự gửi lên.
Đối chứng: B1x2 = hỏi prompt gốc 2 lần với temperature 0,7 (cùng số lần gọi lớn hơn) KHÔNG làm ở đây; ghi là thiếu.
python p4_setreader.py [từ] [đến]"""
from common import *
os.chdir(os.path.dirname(os.path.abspath(__file__)))
A0,A1=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (60,120)   # câu 0-59 đã được đọc khi lập giả thuyết
E=[json.loads(l) for l in open(P+'/e2.jsonl')][A0:A1];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
L='''You are a precise document analysis assistant. Use ONLY your assigned document chunk.

Several different people, works or places can match a question. Do NOT decide which one is meant: report every match, and say what the chunk calls it.

Output JSON only:
[{{"entity": "full name or title exactly as the chunk gives it, with any year or qualifier", "quote": "exact verbatim quote", "value": "what the quote says about the question, or null if it only identifies the entity"}}]
At most 5 items. If nothing in the chunk concerns the question, output exactly []


**Document Chunk:**
{c}

**Question:**
{q}
'''
def paras(ev,K):
    """đoạn trong chunk mà câu trích thuộc về: tách ở '...', mỗi mảnh >= 5 từ gán cho MỘT đoạn khớp nhất (>= 0,9 số từ)"""
    B=re.split(r'(?:^|\n\n)(?=Paragraph \d+: )',K);O=set()
    for f in re.split(r'\.\.\.|…|\\n|\n',re.sub(r'Paragraph \d+:','',ev)):
        x=norm(f).split()
        if len(x)<5: continue
        sc=[sum(w in y for w in x)/len(x) for y in (set(norm(b).split()) for b in B)];i=max(range(len(B)),key=sc.__getitem__)
        if sc[i]>=.9: O.add(re.sub(r'^Paragraph \d+: ','',B[i]).strip())
    return O
def items(t):   # chịu được JSON bị cắt giữa chừng
    return [dict(quote=json.loads('"'+m+'"') if '\\' in m and not m.endswith('\\') else m) for m in re.findall(r'"quote"\s*:\s*"((?:[^"\\]|\\.)*)',t)]
S=[];X=[]
for n,e in enumerate(E):
    K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);GP={p.strip() for p in e['gp']};a=set();b=set();na=nb=ca=cb=bad=0
    for q in dict.fromkeys(r['q'] for r in e['A']['rounds']):
        r=next(r for r in e['A']['rounds'] if r['q']==q)
        for i,t in enumerate(r['raw']):
            if not re.match(r'\W*unknown',t,re.I):
                pa=paras(str((parse_sub(t) or {}).get('evidence') or ''),K[i]);a|=pa&GP;na+=len(pa-GP);ca+=len(t)
            t2=gen('<|im_start|>user\n'+L.format(c=K[i],q=q)+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n',1024)
            for d in items(t2):
                pb=paras(d['quote'],K[i]);b|=pb&GP;nb+=len(pb-GP);bad+=not pb
            cb+=len(t2)
    G=len(e['gp']);X.append(dict(id=e['id'],set=e['set'],ok=e['A']['sub_em'],a=len(a)/G,b=len(b)/G,fa=len(a)==G,fb=len(b)==G,na=na,nb=nb,ca=ca,cb=cb,bad=bad))
    if n%10==0: print(n,flush=True)
json.dump(X,open('p4.json','w'))
for s in('hqa','2wiki','cả hai'):
    Y=[x for x in X if s in('cả hai',x['set'])]
    if Y: print(s,'n',len(Y),'| đủ mọi đoạn vàng: B1',sum(x['fa'] for x in Y),'danh sách',sum(x['fb'] for x in Y),'| recall đoạn',boot([x['b']-x['a'] for x in Y]),'| đoạn không vàng/câu %.1f → %.1f | ký tự/câu %.0f → %.0f | câu trích không định vị được %d'%(*(sum(x[k] for x in Y)/len(Y) for k in('na','nb','ca','cb')),sum(x['bad'] for x in Y)))
Y=[x for x in X if not x['ok']]
if Y: print('riêng câu A sai: n',len(Y),'đủ vàng B1',sum(x['fa'] for x in Y),'danh sách',sum(x['fb'] for x in Y))
