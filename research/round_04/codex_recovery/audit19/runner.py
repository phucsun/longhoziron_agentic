import sys,os,subprocess,tempfile,random,json,time,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
old=here.parent/'live18'
sys.path[:0]=[str(here),str(old)]
from integrated import compose
from alternatives import linear,rules

def episode(folder,case,arm,i,dest):
    sys.path.insert(0,folder)
    import experiment,runtime,policy
    stats=dict(drd=0,linear=0,direct=0,learn=0,solver_ns=0,callback_ns=0)
    decide=policy.decide
    def measured(b,p,l,rs,read,solver,arm):
        def query(n):
            if stats.get('q',0)>=2:raise policy.Refusal('probe limit')
            stats['q']=stats.get('q',0)+1
            start=time.perf_counter_ns()
            try:return read(n)
            finally:stats['callback_ns']+=time.perf_counter_ns()-start
        def solve(*args,**kwargs):
            engine='linear' if branch=='noDRD' else 'drd'
            stats[engine]+=1
            start=time.perf_counter_ns()
            try:return (linear if engine=='linear' else solver)(*args,**kwargs)
            finally:stats['solver_ns']+=time.perf_counter_ns()-start
        if branch=='direct':
            stats['direct']+=1
            return rules(b,p,l,rs,query,policy)
        return decide(b,p,l,rs,query,solve,arm)
    branch=arm
    runtime.decide=measured
    # Force disabled imports only in this arm, count actual calls by source.
    if arm=='noLearn':
        for key in ['learn','model','represent']:sys.modules[key]=None
    def profile(frame,event,arg):
        if event=='call' and ('/representation13/' in frame.f_code.co_filename or
                              '/transfer14/model.py' in frame.f_code.co_filename):
            stats['learn']+=1
    sys.setprofile(profile)
    mapped='proposed' if arm in ('direct','noLearn','noDRD') else arm
    # Stage each trace separately to avoid filename collisions before labelling.
    with tempfile.TemporaryDirectory(dir=here) as tmp:
        try:experiment.run(case,mapped,int(i),tmp)
        finally:
            sys.setprofile(None)
            for f in Path(tmp).glob('*.json'):
                r=json.loads(f.read_text())
                r.update(arm=arm,counters=stats)
                with (Path(dest)/f'{case}-{arm}-{i}.json').open('x') as out:
                    json.dump(r,out)
def batch(jobs,dest,n,script):
    dest.mkdir()
    with tempfile.TemporaryDirectory(dir=here.parent) as tmp:
        compose(Path(tmp))
        def launch(job):
            c,a,i=job
            return subprocess.run([sys.executable,'-I','-B',str(script),tmp,c,a,str(i),str(dest)]).returncode
        with ThreadPoolExecutor(n) as pool:
            codes=list(pool.map(launch,jobs))
        if any(codes):raise RuntimeError([j for j,k in zip(jobs,codes) if k])
if __name__=='__main__':
    if len(sys.argv)>1:episode(*sys.argv[1:])
    else:
        jobs=[(c,a,i) for i in range(201,204) for c in ('C','hot','quiet') for a in
              'control original checked three all dependency temporal readall direct noDRD noLearn proposed'.split()]
        random.Random(190).shuffle(jobs)
        batch(jobs,here/'live',5,Path(__file__).resolve())
