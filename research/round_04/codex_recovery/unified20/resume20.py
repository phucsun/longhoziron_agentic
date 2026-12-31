"""Single-use continuation. Interrupted workers 68..72 have no output, never replace."""
import random
import subprocess
from run import here, arms, batch

def queue():
    jobs = [(c,a,i) for i in range(401,404) for c in ('C','hot','quiet') for a in arms]
    random.Random(200).shuffle(jobs)
    return jobs

if __name__ == '__main__':
    subprocess.run(['sha256sum','-c','--quiet','checkpoint.sha'],cwd=here,check=True)
    jobs = queue()
    assert {f.stem for f in (here/'primary').glob('*.json')} == {'%s-%s-%d'%j for j in jobs[:67]}
    assert jobs[67:72] == [('quiet','static',402),('quiet','full',402),('hot','readall',401),
                           ('hot','shared',402),('hot','full',402)]
    batch('tail',[jobs[72:]])
