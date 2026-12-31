"""PARSER chạy lại qua một server vLLM. Prompt, vòng lặp và cách chấm theo repo cuhk-parser/PARSER (eval/).
python run.py data/x.json out.jsonl --n 100 [--lead MODEL --lead-url URL] [--jobs 2]   (chạy lại thì tự làm tiếp)"""
import argparse,concurrent.futures as cf,json,os,re,string,threading,time,urllib.request
SYS='''You are an intelligent helper responsible for answering complex multi-hop questions. Multiple agents exist, each with access to a different chunk of a long document. The evidence you need may be spread across chunks. You must use the `query_agents` tool to retrieve information, then synthesize the final answer.

# How to work (multi-turn)

1. After thinking, when you need evidence from the document, call the tool `query_agents` with a clear natural-language `query`. The same query is broadcast to every agent; each searches only its chunk.
2. Read the tool response (JSON summarizing agent findings) and decide whether you need another query.
   - **CRITICAL: DO NOT GIVE UP EASILY.** If a query returns no results, or only partial results, you MUST NOT immediately conclude "Information not available".
   - Instead, you MUST simplify, rephrase, or break down your query into smaller parts and call `query_agents` again.
   - You MUST make multiple different attempts to query the agents before giving up. Only output the final answer when you are absolutely certain no more information can be found after exhausting multiple search strategies.
3. After thinking, when you can answer the question, write the final answer only inside <answer>your answer</answer>.
'''
SUB='''You are a precise document analysis assistant. Your task is to answer questions based ONLY on the information in your assigned document chunk.


## Core Principles
1. **Strict Evidence-Based**: Answer ONLY if the chunk contains explicit information
2. **Verbatim Extraction**: Evidence must be exact quotes, not paraphrases
3. **Binary Output**: Either provide JSON with evidence, or output exactly "Unknown"

## Response Protocol

### If Evidence Exists
```json
{{"evidence": "Exact verbatim quote from the chunk that supports the answer. Must be copy-paste accurate.", "answer": "Concise answer based on the evidence"}}
```

### If No Evidence
Output exactly "Unknown" without any other text


## Examples

Example 1:
Document Chunk: <A chunk of text that contains the information about the invention of the telephone>
Question: Who invented the telephone?
Response:
```json
{{"evidence": "In 1876, Alexander Graham Bell was awarded the first US patent for the invention of the telephone.", "answer": "Alexander Graham Bell"}}
```

Example 2:
Document Chunk: <A chunk of text that contains no information about the invention of the telephone>
Question: Who invented the telephone?
Response: Unknown


## Your Task

**Document Chunk:**
{chunk_content}

**Question:**
{question}

Analyze the chunk against the question. Output ONLY the required format above, JSON or "Unknown". Do NOT provide any explanations or additional text.
'''
TOOL={"type":"function","function":{"name":"query_agents","description":"Broadcast a query to all document agents in parallel. Each agent reads only its chunk and may return evidence and a partial answer. The tool response is a JSON string of aggregated findings.","parameters":{"type":"object","properties":{"query":{"type":"string","description":"Question or search query to send to every agent."}},"required":["query"]}}}
TOOLS_TXT="# Tools\n\nYou have access to the following functions:\n\n<tools>\n"+json.dumps(TOOL)+"\n</tools>\n\nIf you choose to call a function ONLY reply in the following format with NO suffix:\n\n<tool_call>\n<function=example_function_name>\n<parameter=example_parameter_1>\nvalue_1\n</parameter>\n<parameter=example_parameter_2>\nThis is the value for the second parameter\nthat can span\nmultiple lines\n</parameter>\n</function>\n</tool_call>\n\n<IMPORTANT>\nReminder:\n- Function calls MUST follow the specified format: an inner <function=...></function> block must be nested within <tool_call></tool_call> XML tags\n- Required parameters MUST be specified\n- You may provide optional reasoning for your function call in natural language BEFORE the function call, but NOT after\n- If there is no function call available, answer the question like normal with your current knowledge and do not tell the user about function calls\n</IMPORTANT>"
HINT='Invalid step: start with a short Thinking section (what you know, what you need, what you will do), then either call `query_agents` via <tool_call>...</tool_call> with `{"query": "..."}`, or give the final answer as <answer>your answer</answer>.'
E1='<|im_end|>\n'
def lead_prompt(q): return '<|im_start|>system\n'+TOOLS_TXT+'\n\n'+SYS.strip()+E1+'<|im_start|>user\n## Question\n\n'+q+E1+'<|im_start|>assistant\n<think>\n'
def sub_prompt(c,q): return '<|im_start|>user\n'+SUB.format(chunk_content=c,question=q).strip()+E1+'<|im_start|>assistant\n<think>\n\n</think>\n\n'
def after(out,obs,tool): # nối thêm vào chuỗi, giữ nguyên phần suy nghĩ như repo gốc
    return out+E1+'<|im_start|>user\n'+('<tool_response>\n'+obs+'\n</tool_response>' if tool else obs)+E1+'<|im_start|>assistant\n<think>\n'
USE=dict(prompt=0,cached=0,out=0);LK=threading.Lock()
def gen(url,model,prompt,temp,mx,stop):
    b=json.dumps(dict(model=model,prompt=prompt,temperature=temp,max_tokens=mx,stop=stop)).encode()
    for k in range(4):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(url+'/completions',b,{'Content-Type':'application/json'}),timeout=900));break
        except urllib.error.HTTPError as e:
            if e.code<500: raise RuntimeError(e.read()[:400])
            err=e
        except OSError as e: err=e
        time.sleep(3*2**k)
    else: raise RuntimeError(f'server lỗi: {err}')
    u=r.get('usage') or {}
    with LK: USE['prompt']+=u.get('prompt_tokens',0);USE['out']+=u.get('completion_tokens',0);USE['cached']+=((u.get('prompt_tokens_details') or {}).get('cached_tokens') or 0)
    c=r['choices'][0];return c['text'],c.get('stop_reason')
def parse_sub(s):
    m=re.search(r'```json\s*(.*?)\s*```',s,re.S) or re.search(r'(\{.*\})',s,re.S)
    if m:
        t=m[1]
        for f in(json.loads,lambda x:json.loads(re.sub(r'[\n\t]',' ',x))):
            try: d=f(t);return {k:d[k] for k in('evidence','answer') if d.get(k)} or None
            except Exception: pass
        d={k:g[1] for k in('evidence','answer') if (g:=re.search(rf'"{k}"\s*:\s*"(.*?)"\s*(?:,\s*"|\}}|$)',t,re.S))}
        if d:return d
    return {'raw_response':s.strip()} if len(s.strip())>64 else None
def calls(t):
    o=[]
    for b in re.findall(r'<tool_call>(.*?)</tool_call>',t,re.S):
        m=re.search(r'<function\s*=\s*query_agents\s*>.*?<parameter\s*=\s*query\s*>\s*(.*?)\s*</parameter>',b,re.S)
        if m:o.append(m[1])
        else:
            try:o.append(json.loads(b)['arguments']['query'])
            except Exception:pass
    return o
def norm(s): return ' '.join(re.sub(r'\b(a|an|the)\b',' ',''.join(c for c in str(s).lower() if c not in string.punctuation)).split())
def sub_em(p,G): p=norm(p);return any(norm(g) in p or p in norm(g) for g in G)          # đúng như repo, hai chiều
def strict(p,G): return any(f' {norm(g)} ' in f' {norm(p)} ' for g in G if norm(g)) and p!='No answer found'
def answer(t):
    m=re.findall(r'<answer>(.*?)</answer>',t,re.S);return m[-1].strip() or 'No answer found' if m else 'No answer found'
def chunks(ctx,count,mx):
    S=[f'Paragraph {i}: {p.strip()}' for i,p in enumerate(re.split(r'(?:^|\n)Document\s\d+:\s*',ctx)) if p.strip()]
    O=[];cur='';n=0
    for s in S:
        k=count(s)
        if cur and n+k<mx: cur+='\n\n'+s;n+=k+1
        else:
            if cur:O.append(cur)
            cur=s;n=k+1
    return O+[cur]
def episode(r,a,pool,count):
    C=chunks(r['context'],count,a.chunk);seq=lead_prompt(r['input']);R=[];txt='';bad=0;t0=time.time();status='max_iter'
    for it in range(a.iters):
        try: out,_=gen(a.lead_url,a.lead,seq,0.0,2048,['<|im_end|>'])
        except RuntimeError as e:
            if 'context' in str(e).lower() or 'length' in str(e).lower(): status='context_full';break
            raise
        out=out.rstrip();txt+=out;qs=calls(out)
        if qs:
            obs=[]
            for q in qs:
                def one(c): return gen(a.sub_url,a.sub,sub_prompt(c,q),a.temp,512,['unknown','Unknown',' unknown',' Unknown'])
                F={};cut=0
                for i,(s,why) in enumerate(pool.map(one,C)):
                    if why and 'nknown' in str(why):
                        cut+=len(s.strip())>20;continue      # cut: có nội dung nhưng bị chuỗi dừng loại
                    d=parse_sub(s)
                    if d:F[f'agent_{i}']=d
                R.append(dict(q=q,found=F,cut=cut));obs.append(json.dumps(F,indent=2,ensure_ascii=False) if F else 'No agents found relevant information for this query.')
            seq+=after(out,'\n</tool_response>\n<tool_response>\n'.join(obs),True)
        elif answer(out)!='No answer found': status='answered';break
        else: bad+=1;seq+=after(out,HINT,False)
    p=answer(txt);st=(re.findall(r'\*\*(.*?)\*\*',txt) or [''])[-1].strip()
    if not sub_em(p,r['answers']) and st and sub_em(st,r['answers']): p=st                 # quy tắc phụ của repo
    return dict(id=r.get('id',r['input']),q=r['input'],gold=r['answers'],pred=p,sub_em=sub_em(p,r['answers']),strict=strict(p,r['answers']),status=status,bad=bad,
      n_chunks=len(C),rounds=R,hops=r.get('hops'),chunk_of={h['doc']:next((i for i,c in enumerate(C) if re.search(rf'(?:^|\n)Paragraph {h["doc"]}: ',c)),None) for h in r.get('hops') or []},sec=round(time.time()-t0),trace=txt)
def main():
    A=argparse.ArgumentParser();A.add_argument('data');A.add_argument('out');U='http://localhost:8000/v1'
    for k,v in dict(n=10**9,chunk=4096,iters=16,jobs=2,workers=16).items():A.add_argument('--'+k,type=int,default=v)
    A.add_argument('--lead',default='Qwen/Qwen3.5-4B');A.add_argument('--sub',default='Qwen/Qwen3.5-4B');A.add_argument('--lead-url',default=U);A.add_argument('--sub-url',default=U)
    A.add_argument('--tokenizer',default='Qwen/Qwen3.5-4B');A.add_argument('--temp',type=float,default=.7);a=A.parse_args()
    if a.tokenizer=='approx': count=lambda s:len(s)//4
    else:
        from transformers import AutoTokenizer
        T=AutoTokenizer.from_pretrained(a.tokenizer);count=lambda s:len(T.encode(s))
        # tự kiểm: chuỗi tự dựng phải trùng template chính thức
        o=T.apply_chat_template([dict(role='system',content=SYS),dict(role='user',content='## Question\n\nx\n')],tools=[TOOL],tokenize=False,add_generation_prompt=True,enable_thinking=True)
        s=T.apply_chat_template([dict(role='user',content=SUB.format(chunk_content='c',question='x'))],tokenize=False,add_generation_prompt=True,enable_thinking=False)
        assert o==lead_prompt('x'),'Prompt agent chính LỆCH template: dừng, gửi lỗi này lại';assert s==sub_prompt('c','x'),'Prompt agent đọc LỆCH template'
    D=json.load(open(a.data,encoding='utf-8'))[:a.n];done=set()
    if os.path.exists(a.out): done={json.loads(l)['id'] for l in open(a.out,encoding='utf-8')}
    todo=[r for r in D if r.get('id',r['input']) not in done];print(f'{len(todo)} câu cần chạy, {len(done)} đã xong',flush=True);t0=time.time();ok=0
    with cf.ThreadPoolExecutor(a.workers) as pool,cf.ThreadPoolExecutor(a.jobs) as ex,open(a.out,'a',encoding='utf-8') as g:
        for n,f in enumerate(cf.as_completed([ex.submit(episode,r,a,pool,count) for r in todo]),1):
            try:e=f.result()
            except Exception as x:print('LỖI, câu này sẽ chạy lại lần sau:',repr(x)[:300],flush=True);continue
            g.write(json.dumps(e,ensure_ascii=False)+'\n');g.flush();ok+=e['sub_em'];dt=time.time()-t0
            print(f"{n}/{len(todo)} đúng {ok} | {e['status']} | {len(e['rounds'])} lượt hỏi, {e['n_chunks']} chunk | còn ~{dt/n*(len(todo)-n)/60:.0f} phút | token vào {USE['prompt']/1e6:.2f}M (cache {USE['cached']/1e6:.2f}M)",flush=True)
if __name__=='__main__':main()
