"""Post hoc CPU only. Same observations, all available sensor values, no I/O."""
import json,sys,time,statistics
from audit import root,brute,targets
sys.path.insert(0,str(root.parent))
from model import constraints,pairs
tests=[]
for i in range(96):
    history,p,b,archive=json.loads((root/f'c{i}-archive.json').read_text())
    pre,ys,*_=json.loads((root/f'c{i}-ours.json').read_text())
    d,z=[int(e[2]['data']['value']) for e in archive[-2:]]
    tests.append(((history,p,b,pre['x']),(ys,None if i//12==5 else d,z)))
def graph(*args):return set(pairs(*constraints(*args)))
timer={brute:[],graph:[]}
for j in range(10):
    for args,obs in tests:
        answers=[]
        for method in ([brute,graph] if j%2 else [graph,brute]):
            start=time.process_time_ns()
            result=targets(method(*args),*obs)
            timer[method].append((time.process_time_ns()-start)/1000)
            answers.append(result)
        assert answers[0]==answers[1]
for m,s in timer.items():print(m.__name__,statistics.median(s),sum(s)/len(s))
