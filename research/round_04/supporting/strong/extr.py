"""Bộ trích của S2G-RAG (nguyên văn Bảng 16) có bỏ câu mang đáp án của chặng sau khi đoạn tới TRƯỚC cầu nối không?
Mỗi ca tới sớm hẳn (early.json, strict): cùng 6 đoạn, cùng câu, chỉ đổi MISSING FACTS:
 A = mục thiếu lúc đoạn tới (như S2G) · B = mục thiếu của chính chặng đó, đã biết cầu nối (trích lại muộn) · C = lặp A nhưng đảo thứ tự câu (mức nhiễu)
Trúng = có chọn ít nhất một câu của đoạn vàng chứa đáp án chặng. Nhãn từ dữ liệu. python3 extr.py BACKEND [số ca]"""
import sys,json,re,random;sys.path[:0]=['../actions','../verify'];import loop as L,run_strong as R,hashlib,os
from run import norm
from concurrent.futures import ThreadPoolExecutor
SY='''You are a sentence-level evidence selector for a multi-hop RAG system.
You will receive:
1. an ORIGINAL QUESTION,
2. MISSING FACTS that describe what information is still missing,
3. a numbered list of SENTENCES from retrieved documents.
Your task is to select the sentence ids that maximize answerability for the ORIGINAL QUESTION.
Selection policy:
1. First prioritize sentences that fill the MISSING FACTS, especially bridge entities, attributes, relations, and evidence spans needed for the next hop.
2. Then prioritize sentences that directly support the final answer to the ORIGINAL QUESTION.
3. Prefer sentences that are self-contained and explicit:
- they mention the key entity, relation, attribute, date, number, or answer-bearing fact;
- they remain understandable when extracted alone.
4. If a selected sentence depends on nearby context to be understandable or useful, include the minimal additional sentence(s) needed to preserve that context.
5. Do not infer, rewrite, paraphrase, or generate evidence text. Only return ids from the provided list.
6. If no sentence is useful, return an empty list.
Output format (strict):
Return exactly one JSON object and nothing else:
{"evidence_global_ids": [1, 5, 7]}
Constraints:
- "evidence_global_ids" must be a JSON array of integers.
- Select at most K sentences, where K is given in the user message.
- Only use ids that appear in the numbered sentence list.
- Do not repeat ids.'''
KS=6   # bài không nêu K của bộ trích trong phần đọc được; 6 = số đoạn mỗi lượt
R.SYS=SY
def sents(p):t,b=(p.split('\n',1)+[''])[:2];return [(t,s.strip()) for s in re.split(r'(?<=[.!?])\s+(?=[A-Z"\'(\[])',b.replace('\n',' ')) if s.strip()]
def gapf(q):
    if '>>' in q:t,s=[x.strip() for x in q.split('>>')];return f'target: {t}; slot: {s}; description: {s} of {t}'
    return 'description: '+q
def main(B,n):
    D={r['id']:r for r in json.load(open('../parser_pilot/data/musique16k_diag.json'))};E=[x for x in json.load(open('early.json')) if x['strict']];random.Random(61).shuffle(E);E=E[:n]
    f={'claude':R.claude,'codex':R.codex}.get(B) or R.local(B);out=f"extr_{B.replace(':','_')}.jsonl";C={(z:=json.loads(l))['key']:z for l in open(out)} if os.path.exists(out) else {};g=open(out,'a')
    def one(x):
        r=D[x['id']];ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];H=r['hops'];k=x['k'];j=num.index(int(H[k]['doc']));sub=re.sub(r'#(\d+)',lambda m:H[int(m[1])-1]['a'],H[k]['q']);a=norm(H[k]['a']);z={}
        S=[(d,t,s) for d in x['top'] for t,s in sents(ix.P[d])];gold={i for i,(d,t,s) in enumerate(S) if d==j and f' {a} ' in f' {norm(s)} '}
        if not gold:return None
        for c,gp in(('A',x['gap']),('B',sub),('C',x['gap'])):
            O=list(range(len(S)))
            if c=='C':random.Random(x['id']).shuffle(O)
            p=f"ORIGINAL QUESTION:\n{r['input']}\n\nMISSING FACTS:\n- {gapf(gp)}\n\nSENTENCES:\n"+'\n'.join(f'[{n}] ({S[i][1]}) {S[i][2]}' for n,i in enumerate(O,1))+f'\n\nK = {KS}';key=hashlib.md5((B+p).encode()).hexdigest()
            if key not in C:
                y=f(p)|dict(key=key,id=x['id'],k=k,c=c);C[key]=y;g.write(json.dumps(y,ensure_ascii=False)+'\n');g.flush()
            y=C[key];q=R.js(y['text']);I=(q or {}).get('evidence_global_ids');z[c]=None if not isinstance(I,list) or y['tool'] else int(any(isinstance(i,int) and 1<=i<=len(O) and O[i-1] in gold for i in I));z[c+'n']=len(I or [])
        return x|z|dict(dist=norm(H[k]['q']),hopn=len(H),gap=x['gap'],late=sub,ans=H[k]['a'])
    with ThreadPoolExecutor(4 if B in('claude','codex') else 1) as ex:Z=[z for z in ex.map(one,E) if z]
    json.dump(Z,open(f"extr_{B.replace(':','_')}.json",'w'),ensure_ascii=False,indent=1);n=len(Z);print(B,'ca',n,'hỏng',sum(z[c] is None for z in Z for c in 'ABC'),{c:sum(z[c] or 0 for z in Z) for c in 'ABC'},'| B hơn A',sum((z['B'] or 0)>(z['A'] or 0) for z in Z),'A hơn B',sum((z['B'] or 0)<(z['A'] or 0) for z in Z),'| C hơn A',sum((z['C'] or 0)>(z['A'] or 0) for z in Z),'A hơn C',sum((z['C'] or 0)<(z['A'] or 0) for z in Z),'| số câu chọn TB',{c:round(sum(z[c+'n'] for z in Z)/n,1) for c in 'ABC'})
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 999)
