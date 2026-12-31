import json,random,subprocess,sys,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'live18')]
from integrated import compose
arms='control direct readall cold shared static lookup point uncertain full'.split()

def build(folder):
    compose(folder)
    path=folder/'experiment.py'
    code=path.read_text().replace("if case=='C':post=", "if case in ('C','early'):post=")
    code=code.replace("        s.before=s.source()", """        if case=='early':create(s,post)
        s.before=s.source()""").replace('        create(s,post)\n',"        if case!='early':create(s,post)\n")
    assert code.count("case=='early'")==1
    path.write_text(code)

def episode(folder,case,branch,i,dest):
    sys.path.insert(0,folder)
    import experiment,runtime,policy
    import learner20 as recovery
    i=int(i)
    history=recovery.train() if branch in ('lookup','point','uncertain','full','online') else []
    prior=[]
    if branch=='online':
        for step in range(411,i):
            f,=Path(dest).glob(f'*-online-{step}.json')
            for x,y in json.loads(f.read_text())['evidence']['observed']:
                prior.append((tuple(x),y))
        history+=prior
    trace=dict(training=len(history))
    def decide(b,p,l,rs,read,solver,arm):
        return recovery.choose(policy,b,p,l,rs,lambda ns:{n:read(n) for n in ns},
                               branch,history,trace,audit=branch=='online' and i%2==0)
    runtime.decide=decide
    # Preserve raw continuity for all learners and the final inherited obligations.
    with tempfile.TemporaryDirectory(dir=here) as tmp:
        try:experiment.run(case,'control' if branch=='control' else 'direct',i,tmp)
        finally:
            for f in Path(tmp).glob('*.json'):
                r=json.loads(f.read_text())
                r.update(arm=branch,evidence=trace)
                with (Path(dest)/f'{case}-{branch}-{i}.json').open('x') as out:
                    json.dump(r,out)
def batch(name,jobs,script=__file__):
    dest=here/name
    dest.mkdir()
    with tempfile.TemporaryDirectory(dir=here.parent) as tmp:
        build(Path(tmp))
        def launch(job):
            c,a,i=job
            return subprocess.run([sys.executable,'-I','-B',str(script),tmp,c,a,str(i),str(dest)]).returncode
        with ThreadPoolExecutor(5) as pool:
            failures=[]
            for block in jobs:
                for job,code in zip(block,pool.map(launch,block)):
                    if code:failures.append(job)
            if failures:raise RuntimeError(failures)
if __name__=='__main__':
    if len(sys.argv)>2:episode(*sys.argv[1:])
    elif sys.argv[1]=='primary':
        jobs=[(c,a,i) for i in range(401,404) for c in ('C','hot','quiet') for a in arms]
        random.Random(200).shuffle(jobs)
        batch('primary',[jobs])
    elif sys.argv[1]=='shift':
        batch('shift',[[(c,a,i) for a in arms+['online']] for i,c in enumerate(('early','early','early','C'),411)])
