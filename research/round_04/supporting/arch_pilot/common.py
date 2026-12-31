import hashlib,json,os,re,sys,time,urllib.request
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','parser_pilot');sys.path.insert(0,P)   # chỉ đọc
from run import norm,strict,sub_em,answer,parse_sub,sub_prompt,chunks
FAKE=os.environ.get('FAKE');CF='cache.jsonl';C={}
if os.path.exists(CF) and not FAKE:
    for l in open(CF): k,v=json.loads(l);C[k]=v
def gen(p,mx):
    if FAKE: return 'x <answer>fake</answer>' if mx==400 else '{"evidence":"","answer":"Unknown"}'
    k=hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()
    if k not in C:
        b=json.dumps(dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(temperature=0,seed=0,num_predict=mx,num_ctx=16384,stop=['<|im_end|>']))).encode()
        for n in range(4):   # lỗi mạng/timeout tạm thời: thử lại, không nuốt lỗi
            try: r=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b),timeout=600));break
            except OSError as e:
                if n==3: raise
                print('THỬ LẠI',n+1,repr(e)[:120],flush=True);time.sleep(5*4**n)
        with open('calls_meta.jsonl','a') as g: g.write(json.dumps([k,mx,len(p),r.get('prompt_eval_count'),r.get('eval_count'),r.get('done_reason'),r.get('total_duration')])+'\n')
        if (r.get('prompt_eval_count') or 0)+(r.get('eval_count') or 0)>=16380: print('CẢNH BÁO chạm num_ctx, có thể bị cắt:',k[:12],flush=True)
        C[k]=r['response']
        with open(CF,'a') as g: g.write(json.dumps([k,C[k]])+'\n')
    return C[k]
def chat(u,mx): return gen('<|im_start|>user\n'+u+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n',mx)
def boot(v,B=4000):
    import random;R=random.Random(0);z=sorted(sum(R.choices(v,k=len(v)))/len(v) for _ in range(B));return f'{100*sum(v)/len(v):+.1f} [{100*z[B//40]:+.1f}; {100*z[-B//40]:+.1f}] thắng {sum(x>0 for x in v)} thua {sum(x<0 for x in v)}'
