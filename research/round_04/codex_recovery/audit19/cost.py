import sys,json,itertools,statistics,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from runner import here,old,batch,rules
from tally import rows,score
def envelope():
    out={True:[],False:[]}
    downtime=[]
    r=rows(old/'data')
    for (c,a,i),z in r.items():
        if c!='multi' or a not in ('all','temporal','proposed','readall'):continue
        w=score(z,r[c,'control',i])
        out[a in ('proposed','readall')].append(w['elapsed'])
        downtime.append(w['down']/w['restart'])
    return out,statistics.mean(downtime)
def choose(plan,readers,limit,times,loss,queries):
    choices=[]
    for n,op in plan.items():
        if op=='wait' and 'recreate' in readers[n].allowed:choices.append([op,'recreate'])
        else:choices.append([op])
    frontier=[]
    for ops in itertools.product(*choices):
        worst=max(times['wait' in ops])
        cost=(5+loss)*ops.count('recreate')+ops.count('reload')+.1*queries
        frontier.append((worst,cost,dict(zip(plan,ops))))
    feasible=[z for z in frontier if z[0]<=limit]
    return min(feasible,key=lambda z:z[1])[2] if feasible else None,frontier

def episode(folder,c,arm,i,dest):
    sys.path.insert(0,folder)
    import experiment,runtime,policy,tempfile
    times,loss=envelope()
    info={}
    def infer(b,p,l,rs,read,solver,arm):
        counter=[]
        def get(n):
            counter.append(n)
            return read(n)
        patch,plan=rules(b,p,l,rs,get,policy)
        if branch=='restart':plan={n:'recreate' if op=='wait' else op for n,op in plan.items()}
        if branch.startswith('D'):
            plan,frontier=choose(plan,{r.name:r for r in rs},int(branch[1:]),times,loss,len(counter))
            info['frontier']=frontier
            if plan is None:raise policy.Refusal('no empirical feasible action')
        return patch,plan
    runtime.decide=infer
    branch=arm
    with tempfile.TemporaryDirectory(dir=here) as tmp:
        try:experiment.run(c,'control' if branch=='control' else 'proposed',int(i),tmp)
        finally:
            for f in Path(tmp).glob('*.json'):
                r=json.loads(f.read_text())
                r.update(arm=branch,**info)
                with (Path(dest)/f'{c}-{branch}-{i}.json').open('x') as out:json.dump(r,out)
if __name__=='__main__':
    if len(sys.argv)>1:episode(*sys.argv[1:])
    else:
        for i in [304,305]:
            arms=['control','wait','restart','D30','D115']
            batch([('multi',a,i) for a in (arms if i==304 else arms[::-1])],here/f'cost{i}',5,Path(__file__).resolve())
