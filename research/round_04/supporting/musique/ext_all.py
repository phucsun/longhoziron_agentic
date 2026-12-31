import json,sys,time
from concurrent.futures import ThreadPoolExecutor
from ext2 import ext2
for src,dst in (('dev.json','dev_x.jsonl'),('test.json','test_x.jsonl')):
    t=time.time()
    with ThreadPoolExecutor(2) as ex,open(dst,'w') as g:
        for n,r in enumerate(json.load(open(src))):
            X=list(ex.map(lambda p:ext2('gemma3:4b',r,p),r['P']));g.write(json.dumps(dict(id=r['id'],ext=X))+'\n');g.flush();print(dst,n,round(time.time()-t),flush=True)
