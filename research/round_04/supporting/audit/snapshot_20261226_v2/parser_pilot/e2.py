"""E2 · PARSER nguyên bản trên tập gốc 14K (eval_100), rồi can thiệp SAU trên đúng những gì đã trả về.
A  : PARSER (lead temp 0, tối đa 16 vòng). Lưu phản hồi thô của mọi agent đọc.
F  : trả lời một lượt, không tool, chỉ từ mọi finding A đã nhận  -> agent chính dùng được cái đã có không?
G  : trả lời một lượt từ các đoạn vàng                           -> trần của model này
GF : đoạn vàng + finding của A                                    -> nhiễu gây hại bao nhiêu khi đã đủ bằng chứng
Dùng: python e2.py out.jsonl BAT_DAU KET_THUC"""
import hashlib,json,os,re,sys,time,urllib.request
from run import norm,strict,sub_em,answer,calls,parse_sub,sub_prompt,lead_prompt,after,chunks,HINT
CF='data/cache2.jsonl';C={}
if os.path.exists(CF):
    for l in open(CF): k,v=json.loads(l);C[k]=v
CG=open(CF,'a')
def raw(p,mx):
    b=json.dumps(dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(temperature=0,seed=0,num_predict=mx,num_ctx=16384,stop=['<|im_end|>']))).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b),timeout=300))
def gen(p,mx,warm=None):
    k=hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()
    if k not in C:
        if warm and warm not in W: raw(warm,1);W.add(warm)       # nạp phần chung của chunk một lần
        r=raw(p,mx);C[k]=[r['response'],r['prompt_eval_count'],r['eval_count'],r['done_reason']];CG.write(json.dumps([k,C[k]])+'\n');CG.flush()
    return C[k]
W=set()
KEEP=os.environ.get('KEEP')=='1'   # nhánh S: chỉ loại khi cả phản hồi là Unknown, giữ JSON có câu trích
def load():
    H={x['question']:x for x in json.load(open('data/hotpot_dev.json'))};O=[]
    A=json.load(open('data/hqa_100.json'));B=json.load(open('data/2wiki_100.json'))
    for a,b in zip(A,B):
        for s,r in(('hqa',a),('2wiki',b)):
            P=[p.strip() for p in re.split(r'(?:^|\n)Document\s\d+:\s*',r['context'])][1:]
            if s=='hqa':
                x=H.get(r['input']);T={t for t,_ in x['supporting_facts']} if x else set();g=[i for i,p in enumerate(P) if p.split('\n')[0].strip() in T]
                if len(g)!=len(T): g=[]
            else: g=r['evidence_idx']
            O.append(dict(id=f"{s}-{r['index']}",set=s,type=r.get('type') or (x or {}).get('type'),q=r['input'],a=r['answers'],ctx=r['context'],P=P,g=g))
    return O
def final(txt,G):
    p=answer(txt);st=(re.findall(r'\*\*(.*?)\*\*',txt) or [''])[-1].strip()
    return st if not sub_em(p,G) and st and sub_em(st,G) else p
def parser(r):
    K=chunks(r['ctx'],lambda s:len(s)/3.75,4096);seq=lead_prompt(r['q']);R=[];txt='';status='max_iter'
    for _ in range(16):
        o,pi,po,_d=gen(seq,2048);o=o.rstrip();txt+=o;q=calls(o)
        if not q:
            if answer(o)!='No answer found': status='answered';break
            seq+=after(o,HINT,False);continue
        obs=[]
        for x in q:
            F={};S=[]
            for i,c in enumerate(K):
                p=sub_prompt(c,x);s=gen(p,512,p[:p.index('**Question:**')])[0];S.append(s)
                d=None if (re.match(r'\W*unknown',s,re.I) if KEEP else re.search('[uU]nknown',s)) else parse_sub(s)   # như bản gốc: gặp chuỗi dừng ở đâu cũng loại
                if d:F[f'agent_{i}']=d
            R.append(dict(q=x,raw=S,found=F));obs.append(json.dumps(F,indent=2,ensure_ascii=False) if F else 'No agents found relevant information for this query.')
        seq+=after(o,'\n</tool_response>\n<tool_response>\n'.join(obs),True)
        if len(seq)>55000: status='context_full';break
    return dict(pred=final(txt,r['a']),status=status,rounds=R,trace=txt,n_chunks=len(K),gold_chunk=[next((i for i,c in enumerate(K) if re.search(rf'(?:^|\n)Paragraph {g}: ',c) or re.search(rf'(?:^|\n)Paragraph {g+1}: ',c) and 0),None) for g in r['g']])
def oneshot(q,ev):
    p='<|im_start|>user\nAnswer the question using the evidence below. The evidence may be incomplete or partly irrelevant; still give the single most likely answer.\n\n# Evidence\n'+ev+'\n\n# Question\n'+q+'\n\nReason in at most three sentences, then write the final answer inside <answer>your answer</answer>.<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
    return gen(p,400)[0]
def fnd(A):
    s=[]
    for x in A['rounds']:
        for a,d in x['found'].items():
            l=f"- ({a}) query: {x['q']} | quote: {d.get('evidence') or d.get('raw_response')} | answer: {d.get('answer')}"
            if l not in s:s.append(l)
    return '\n'.join(s) or '(none)'
def sc(p,G): return dict(sub_em=int(sub_em(p,G)),strict=int(strict(p,[G[0]]+[g for g in G[1:] if len(norm(g))>1])))
if __name__=='__main__':
    D=load();out=sys.argv[1];done=set()
    if os.path.exists(out): done={json.loads(l)['id'] for l in open(out)}
    with open(out,'a') as g:
        for r in D[int(sys.argv[2]):int(sys.argv[3])]:
            if r['id'] in done: continue
            t=time.time()
            try:
                A=parser(r);gold='\n\n'.join(r['P'][i] for i in r['g']);f=fnd(A);e=dict(id=r['id'],set=r['set'],type=r['type'],q=r['q'],gold=r['a'],gp=[r['P'][i] for i in r['g']],A=A|sc(A['pred'],r['a']))
                T={'F':f}
                if gold: T|={'G':gold,'GF':gold+'\n\n'+f}
                for k,ev in T.items(): o=oneshot(r['q'],ev);p=final(o,r['a']);e[k]=dict(pred=p,out=o)|sc(p,r['a'])
            except Exception as x: print('LỖI',r['id'],repr(x)[:200],flush=True);continue
            g.write(json.dumps(e,ensure_ascii=False)+'\n');g.flush()
            print(r['id'],{k:e[k]['sub_em'] for k in('A','F','G','GF') if k in e},A['status'],len(A['rounds']),'lượt',A['n_chunks'],'chunk',round(time.time()-t),'s |',A['pred'][:40],'| vàng',r['a'][0][:40],flush=True)
