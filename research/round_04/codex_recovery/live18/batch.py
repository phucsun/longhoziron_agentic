"""Each run is a separate Python process because the frozen stack is a singleton."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,sys,random
def launch(job):
    case,arm,i=job
    cmd=[sys.executable,'-I','-B','experiment.py',case,arm,str(i),'data']
    return subprocess.run(cmd).returncode
def block(jobs,n):
    with ThreadPoolExecutor(n) as pool:
        codes=list(pool.map(launch,jobs))
    if any(codes):raise RuntimeError('failed jobs '+str([j for j,c in zip(jobs,codes) if c]))
if __name__=='__main__':
    if sys.argv[1]=='small':
        jobs=[(c,a,i) for i in range(5) for c in ('L1','L2','C')
              for a in ('original','checked','control','three','proposed')]
        jobs += [(c,'proposed',i) for c in ('stale','denied','conflict') for i in range(5)]
        random.Random(184).shuffle(jobs)
        block(jobs,4)
    else:
        for i in range(int(sys.argv[1]),5):
            arms=['control','three','all','dependency','temporal','readall','proposed']
            random.Random(184+i).shuffle(arms)
            block([('multi',a,i) for a in arms],7)
