"""Collect remaining admissible probe answers on new copies only, after DEV."""
import sys,json
from matched import writer,Cluster,contexts,load28,Path
def run(d):
    c=Cluster(d)
    for i,es,a,old,r,k,get in contexts():
        f=Path(f'matched/{i}.json')
        if not f.exists():continue
        actual=json.loads(f.read_text())
        env=writer(c,c.namespace())
        probes={}
        for x in range(k+1):
            if x in (r,actual['meta']['q']) or x in {v[0] for v in old}:continue
            clone,_,_=env['execute'](0,load28(i,'twin')['demand'],[x])
            probes[x]=clone.log
        with Path(f'matched/other-{i}.json').open('x') as out:json.dump(probes,out)
if __name__=='__main__':run(sys.argv[1])
