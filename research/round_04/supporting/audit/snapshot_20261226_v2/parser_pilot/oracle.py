"""Oracle 2x2 trên PARSER (chạy trên Mac, Ollama qwen3.5:4b). python oracle.py data.json out.jsonl START END
Nhánh: A gốc | B đọc-oracle | D gom-oracle | E1 chỉ bằng chứng vàng (câu) | E2 = E1 + tiêu đề đoạn | E3 cả đoạn + tiêu đề. E1-E3 không gọi agent đọc.
Lệch bài gốc: Q4 (nvfp4), 16K token thay vì 112K, tối đa 16 vòng như bài, agent đọc temperature 0 (để cặp nhánh khớp nhau)."""
import hashlib,json,os,re,sys,time,urllib.request
import run
from run import norm,strict,sub_em,answer,calls,parse_sub,lead_prompt,sub_prompt,after,chunks,HINT
CF='data/cache.jsonl';C={}
if os.path.exists(CF):
    for l in open(CF): k,v=json.loads(l);C[k]=v
CG=open(CF,'a')
def gen(p,mx):
    k=hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()
    if k not in C:
        b=json.dumps(dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(temperature=0,seed=0,num_predict=mx,num_ctx=16384,stop=['<|im_end|>']))).encode()
        r=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b),timeout=300))
        C[k]=[r['response'],r['prompt_eval_count'],r['eval_count']];CG.write(json.dumps([k,C[k]])+'\n');CG.flush()
    return C[k]
def sent(h): # câu trong đoạn vàng chứa đáp án của bước
    S=re.split(r'(?<=[.!?])\s+',h['text']);return next((s for s in S if norm(h['a']) in norm(s)),h['text'])
def ingold(ev,h):
    a,b=norm(ev).split(),set(norm(h['text']).split());return bool(a) and sum(w in b for w in a)/len(a)>=.9
def okA(G): # bỏ đáp án phụ quá ngắn (vd 'in', 'IN') trừ khi là đáp án chính
    return [G[0]]+[g for g in G[1:] if len(norm(g))>2]
def episode(r,arm,iters=16):
    K=chunks(r['context'],lambda s:len(s)//4,4096);H=r['hops']
    where=[next(i for i,c in enumerate(K) if re.search(rf'(?:^|\n)Paragraph {h["doc"]}: ',c)) for h in H]
    title=[re.search(rf'(?:^|\n)Paragraph {h["doc"]}: (.*)',K[w])[1] for h,w in zip(H,where)]
    seq=lead_prompt(r['input']);got=[False]*len(H);R=[];txt='';status='max_iter';lt=rt=0
    for _ in range(iters):
        o,pi,po=gen(seq,2048);o=o.rstrip();txt+=o;lt+=pi+po;q=calls(o)
        if pi+po>16000: status='context_full';break
        if not q:
            if answer(o)!='No answer found': status='answered';break
            seq+=after(o,HINT,False);continue
        obs=[]
        for x in q:
            F=[];read=[]
            if arm in 'ABD':
                for i,c in enumerate(K):
                    s,a,b=gen(sub_prompt(c,x),512);rt+=a+b
                    d=None if 'nknown' in s else parse_sub(s)
                    if d:
                        g=[j for j,w in enumerate(where) if w==i and ingold(str(d.get('evidence','')),H[j])]
                        read.append([i,d,g])
                        if arm!='D' or g: F.append((i,d))
            new=[j for i,d,g in read for j in g if norm(H[j]['a']) in norm(str(d.get('evidence',''))+' '+str(d.get('answer','')))]
            inj=[]
            if arm not in 'AD':
                j=next((j for j in range(len(H)) if not(got[j] or j in new)),None)   # mắt xích kế tiếp còn thiếu
                if j is not None:
                    ev=sent(H[j]) if arm in('B','E1') else f'[{title[j]}] '+(sent(H[j]) if arm=='E2' else H[j]['text'])
                    inj=[j];F=[f for f in F if f[0]!=where[j]]+[(where[j],{'evidence':ev})]
            for j in new+inj: got[j]=True
            D={}
            for i,d in sorted(F,key=lambda t:t[0]): D[f'agent_{i}']=d
            R.append(dict(q=x,read=read,new=new,inj=inj,shown=D));obs.append(json.dumps(D,indent=2,ensure_ascii=False) if D else 'No agents found relevant information for this query.')
        seq+=after(o,'\n</tool_response>\n<tool_response>\n'.join(obs),True)
    p=answer(txt);return dict(id=r['id'],arm=arm,q=r['input'],gold=r['answers'],pred=p,strict=int(strict(p,okA(r['answers']))),sub_em=int(sub_em(p,r['answers'])),status=status,got=got,hops=[[h['q'],h['a'],title[i],where[i],sent(h)] for i,h in enumerate(H)],n_chunks=len(K),rounds=R,lead_tok=lt,read_tok=rt,trace=txt)
if __name__=='__main__':
    D=json.load(open(sys.argv[1]))[int(sys.argv[3]):int(sys.argv[4])];out=sys.argv[2];done=set()
    if os.path.exists(out): done={(e['id'],e['arm']) for e in map(json.loads,open(out))}
    with open(out,'a') as g:
        for r in D:
            for arm in('E1','E2','E3','A','D','B'):
                if (r['id'],arm) in done: continue
                t=time.time()
                try:e=episode(r,arm)
                except Exception as x: print('LỖI',r['id'],arm,repr(x)[:200],flush=True);continue
                g.write(json.dumps(e,ensure_ascii=False)+'\n');g.flush();print(r['id'],arm,e['strict'],e['status'],len(e['rounds']),'vòng',e['got'],round(time.time()-t),'s |',e['pred'][:50],'| vàng',r['answers'][0],flush=True)
