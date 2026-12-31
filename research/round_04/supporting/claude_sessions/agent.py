import json,os,subprocess,sys,tempfile,threading,time
from concurrent.futures import ThreadPoolExecutor
D=json.load(open('../musique/rest.json'));IDS=[48,49,50,52,53];LOG='calls.jsonl';L=threading.Lock()
SYS="You are a reading agent with a small memory. You read a long document in 4 parts, one part per session. Between sessions you remember ONLY the memory text you write. Reply in exactly the requested format, nothing else."
rows=[json.loads(l) for l in open(LOG)] if os.path.exists(LOG) else []
done={(r['i'],r['t']):r for r in rows if r.get('mem') is not None};n=[len(rows)]
def call(i,t,mem):
    with L:
        if n[0]>=20: raise SystemExit('cap 20')
        n[0]+=1
    r=D[i];txt='\n\n'.join(r['P'][5*t-5:5*t])
    p=f"QUESTION (answered after part 4, from memory):\n{r['q']}\n\nCURRENT MEMORY:\n{mem or '(empty)'}\n\nPART {t} OF 4:\n{txt}\n\nWrite the new memory. It replaces the old one, so copy whatever should be kept. Hard limit 400 characters; anything beyond is cut off. Record only facts stated in the document, not your own background knowledge.\nFormat:\nMEMORY: <single line>"
    if t==4: p+="\nANSWER: <short answer to the question, using only the memory and this part>"
    env={k:v for k,v in os.environ.items() if k not in('ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN')}
    t0=time.time();rec=dict(i=i,t=t,mem=None)
    try:
        with tempfile.TemporaryDirectory() as d:
            o=subprocess.run(['claude','-p','--model','opus','--safe-mode','--strict-mcp-config','--disable-slash-commands','--no-session-persistence','--tools','','--system-prompt',SYS,'--output-format','json'],input=p,capture_output=True,text=True,cwd=d,env=env,timeout=240)
        j=json.loads(o.stdout);j=j[-1] if isinstance(j,list) else j;s=j['result'];rec.update(raw=s,models=list(j.get('modelUsage',{})),turns=j.get('num_turns'))
        if j.get('is_error') or 'MEMORY:' not in s: rec['err']=True
        else:
            m=s.split('MEMORY:',1)[1].split('ANSWER:')[0].strip();rec.update(mem=m[:400],len=len(m),ans=s.split('ANSWER:',1)[1].strip() if 'ANSWER:' in s else None)
    except Exception as e: rec.update(err=True,raw=repr(e)[:500]+(o.stdout+o.stderr)[:800] if 'o' in locals() else repr(e)[:500])
    rec['s']=round(time.time()-t0)
    with L: open(LOG,'a').write(json.dumps(rec,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in rec.items() if k!='raw' or rec.get('err')},ensure_ascii=False),flush=True)
    return rec
def q(i,T):
    m=''
    for t in range(1,T+1):
        r=done.get((i,t)) or call(i,t,m)
        if r.get('mem') is None: return
        m=r['mem']
if sys.argv[1]=='one': q(48,1)
else:
    with ThreadPoolExecutor(5) as ex: list(ex.map(lambda i:q(i,4),IDS))
