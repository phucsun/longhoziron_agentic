"""Rebuild the follow-up beside live18. Do not edit the primary implementation."""
import random,sys,subprocess,tempfile,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
def build(out):
    for f in ('runtime.py','policy.py','experiment.py'):
        shutil.copy(here/f,out/f)
    subprocess.run(['patch','-p1','-i',str(here/'retention.patch')],cwd=out,check=True)
if __name__=='__main__':
    jobs=[(c,a,i) for i in range(5) for c in ('hot','quiet')
          for a in ('control','all','dependency','temporal','incarnation','blind','proposed')]
    random.Random(438).shuffle(jobs)
    with tempfile.TemporaryDirectory(dir=here.parent,prefix='.lh18-') as temp:
        out=Path(temp)
        build(out)
        def launch(j):
            c,a,i=j
            return subprocess.run([sys.executable,'-I','-B',str(out/'experiment.py'),c,a,str(i),str(here/'data')]).returncode
        with ThreadPoolExecutor(4) as pool:
            codes=list(pool.map(launch,jobs))
        if any(codes): raise RuntimeError([j for j,x in zip(jobs,codes) if x])
