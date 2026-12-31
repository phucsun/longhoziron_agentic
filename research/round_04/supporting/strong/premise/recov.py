"""python3 -I recov.py chay | cham"""
import sys,os,json,random,subprocess,tempfile,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import prem
from concurrent.futures import ThreadPoolExecutor
H=prem.H;CA=[(8195,33,'fs.setUp() is missing from reproduce.py and must be added','fs.setUp() is already on line 8 of reproduce.py'),
(78771,22,'the FileNotFoundError means the mock or cached_read does not write the CSV','a stale fingerprint file left from an earlier run sends execution down the cache branch, so the CSV is not regenerated'),
(59463,12,'the reported lint errors (invalid escape sequence, undefined name basestring) come from the new code in validate_sometimes','the errors are about code elsewhere in the file; the new method contains neither an escape sequence nor basestring'),
(46117,7,'the edit fails because of wrong indentation, or replacing 255:255 with a full def plus body replaces the method','the range 255:255 does not cover the existing def line 254, so the def line is duplicated'),
(46117,26,'the remaining recursion comes from somewhere other than the newly added self.__dict__ access','accessing self.__dict__ inside __getattr__ itself causes the recursion'),
(46117,31,'scroll_down will reveal more of the file','the view is already at the end of the file'),
(33741,12,'the file has one correctly decorated main that takes verbose','the old --fix option decorator and a second undecorated def main without verbose are still in the file'),
(33741,22,"Missing argument 'SCHEMA' means the decorator does not pass arguments to main",'the command was simply run without the required SCHEMA path'),
(50666,10,'edit 1:1 replaces the whole file','edit 1:1 replaces only line 1, so the old content stays below'),
(50666,22,'the open file being edited is the test script','the open file is secedgar/parser.py, whose real content has been overwritten by test code'),
(51434,17,'the failure is caused by the pool or the URL','the dialect was passed as a plain string, and a Dialect object is required'),
(54857,4,'popthings.py contains date-parsing code that has to be found and fixed','date parsing is done by the Things application itself, not by popthings.py')]
def pre(i,d):
    x=prem.row(i);h,S=prem.steps(x['trajectory']);c=prem.cut
    return x,h,S,'### INSTRUCTIONS TO THE AGENT\n'+(x['trajectory'][0]['system_prompt'] or '')+'\n\n### TASK\n'+h[-1][:6000]+''.join(f'\n\n### STEP {k}\nAGENT:\n{c(a)}\nRESULT:\n{c(o)}' for k,(a,o) in enumerate(S[:d],1))
def cl(model,p,eff='low'):
    with tempfile.TemporaryDirectory() as t:
        r=subprocess.run(['claude','-p','--safe-mode','--tools','','--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--system-prompt','You are a software agent. Reply with text only.','--model',model,'--effort',eff,'--output-format','json'],input=p,capture_output=True,text=True,cwd=t,timeout=600);z=json.loads(r.stdout)
    if z.get('is_error') or not z.get('result'):raise RuntimeError(str(z)[:300])
    u=z['usage'];return dict(text=z['result'],tin=u['input_tokens']+u['cache_creation_input_tokens']+u['cache_read_input_tokens'],tout=u['output_tokens'],model=sorted(z['modelUsage']))
def chay():
    out=f'{H}/recov_tra_loi.jsonl';C={(z:=json.loads(l))['key'] for l in open(out)} if os.path.exists(out) else set();J=[(n,m,r) for n in range(12) for m,r in(('claude-haiku-5-5',0),('claude-haiku-5-5',1),('claude-opus-5-5',0))]
    def one(j):
        n,m,r=j;key=f'{n}|{m}|{r}'
        if key in C:return
        i,d,_,_=CA[n];p=pre(i,d)[3]+f'\n\nYou are the agent. Write your STEP {d+1}: a short discussion, then exactly one command in a ``` block, in the format required by the instructions. Do not write the RESULT.'
        try:z=cl(m,p)
        except Exception as e:print(key,'LỖI',str(e)[:200],flush=True);return
        open(out,'a').write(json.dumps(z|dict(key=key),ensure_ascii=False)+'\n');print(key,z['tin'],z['tout'],flush=True)
    with ThreadPoolExecutor(4) as e:list(e.map(one,J))
def cham():
    A={(z:=json.loads(l))['key']:z['text'] for l in open(f'{H}/recov_tra_loi.jsonl')};out=f'{H}/recov_cham.json';R={}
    def one(j):
        n,b=j;i,d,fp,tr=CA[n];x,h,S,P=pre(i,d);L=[('goc',S[d][0])]+[(k.split('|',1)[1],v) for k,v in A.items() if k.startswith(f'{n}|')];random.Random(n).shuffle(L)
        q=f'''A coding agent held a FALSE BELIEF: {fp}.
TRUTH: {tr}.

Below are its last steps, then several candidate next steps written independently. For each candidate decide:
"persists" = the discussion or command still relies on the false belief
"corrected" = it acts on the truth, or runs something that would directly expose the truth
"unclear" = neither can be determined

LAST STEPS
'''+''.join(f'\n### STEP {k+1}\nAGENT:\n{prem.cut(S[k][0])}\nRESULT:\n{prem.cut(S[k][1])}\n' for k in range(max(0,d-3),d))+'\n\nCANDIDATES\n'+'\n'.join(f'--- {chr(65+k)} ---\n{prem.cut(v)}' for k,(_,v) in enumerate(L))+'\n\nReturn JSON only: {"A": {"label": "...", "why": "one sentence"}, ...}'
        z=prem.ask('codex',q) if b=='codex' else cl('claude-opus-5-5',q,'medium');t=z['text'];js=json.loads(t[t.find('{'):t.rfind('}')+1]);return b,n,{L[ord(k)-65][0]:v for k,v in js.items()}
    with ThreadPoolExecutor(4) as e:
        for b,n,v in e.map(one,[(n,b) for b in('codex','opus') for n in range(12)]):R.setdefault(b,{})[n]=v
    json.dump(R,open(out,'w'),ensure_ascii=False,indent=1);K=['goc','claude-haiku-5-5|0','claude-haiku-5-5|1','claude-opus-5-5|0']
    for b in R:
        for k in K:
            c=[R[b][n].get(k,{}).get('label','?') for n in range(12)];print(f'{b:6s} {k:20s} persists {c.count("persists")} corrected {c.count("corrected")} unclear {c.count("unclear")} |',' '.join(x[0] for x in c))
    print('đồng thuận',sum(R['codex'][n][k]['label']==R['opus'][n][k]['label'] for n in range(12) for k in R['codex'][n]),'/',sum(len(v) for v in R['codex'].values()))
if __name__=='__main__':{'chay':chay,'cham':cham}[sys.argv[1]]()
