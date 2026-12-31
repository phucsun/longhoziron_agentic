"""EXEC-9. python3 exec9.py run | an"""
import sys,os,json,inspect,threading,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
import exec8 as X
H=X.H;F=H+'/ep9.jsonl';NS=(240,480);SEEDS=range(800,805)
def world(seed,n):
    src=inspect.getsource(X.world);assert src.count('range(30)')==2;g=dict(vars(X));exec(src.replace('range(30)',f'range({n//2})'),g);return g['world'](seed)
def cl(model,eff,s,p):
    with tempfile.TemporaryDirectory() as t:r=subprocess.run(['claude','-p','--safe-mode','--tools','','--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--system-prompt',s,'--model',model,'--effort',eff,'--output-format','json'],input=p,capture_output=True,text=True,cwd=t,timeout=900);z=json.loads(r.stdout)
    if z.get('is_error') or not z.get('result'):raise RuntimeError(str(z)[:300])
    u=z['usage'];return z['result'],u['input_tokens']+u['cache_creation_input_tokens']+u['cache_read_input_tokens'],u['output_tokens']
def prog_h(w):   # như PROG nhưng effort high
    old=X.cl;l=threading.local()
    return X.prog(w,3)
def run():
    D={(z['n'],z['seed'],z['arm']) for z in map(json.loads,open(F))} if os.path.exists(F) else set();lk=threading.Lock();eff=threading.local()
    X.cl=lambda m,e,s,p:cl(m,getattr(eff,'v',None) or e,s,p)
    A=dict(DIRECT_H=lambda w:X.direct(w,'high'),PROG=lambda w:X.prog(w,3),PROG_H=lambda w:X.prog(w,3))
    def one(j):
        if j in D:return
        n,s,a=j;w=world(s,n);eff.v='high' if a=='PROG_H' else None
        for k in range(2):
            try:st,l=A[a](w);z=X.score(w,st)|l;break
            except subprocess.TimeoutExpired:z=dict(exact=0,con_sai=0,nhiem=0,pha=0,tin=0,tout=0,turns=[],qua_han=1);break
            except Exception as e:print('LỖI',j,repr(e)[:200],flush=True)
        else:return
        with lk:open(F,'a').write(json.dumps(z|dict(n=n,seed=s,arm=a))+'\n')
    with ThreadPoolExecutor(8) as e:list(e.map(one,[(n,s,a) for n in NS for s in SEEDS for a in A]))
def an():
    Z=[json.loads(l) for l in open(F)]
    for n in NS:
        for a in('DIRECT_H','PROG','PROG_H'):
            E=sorted([z for z in Z if z['n']==n and z['arm']==a],key=lambda z:z['seed']);T=[z for z in E if not z.get('qua_han')];m=max(1,len(T))
            print(f"N={n} {a:9s} ca {len(E)} đúng {sum(z['exact'] for z in E)} {[z['exact'] for z in E]} | quá hạn {len(E)-len(T)} | còn sai {sum(z['con_sai'] for z in T)}/{sum(z['nhiem'] for z in T)} phá {sum(z['pha'] for z in T)} | token vào {sum(z['tin'] for z in T)//m} ra {sum(z['tout'] for z in T)//m} | lệch lịch sử {[z.get('bad') for z in T] if a!='DIRECT_H' else '-'}")
if __name__=='__main__':globals()[sys.argv[1]]()
