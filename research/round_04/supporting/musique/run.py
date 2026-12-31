import json,sys,time
from concurrent.futures import ThreadPoolExecutor
from main import *
D={r['id']:r for r in json.load(open(sys.argv[1]))};L=[json.loads(l) for l in open(sys.argv[2])];t=time.time()
def one(l):
    r=D[l['id']];o=dict(id=r['id'],a=r['a'],gold=r['gold'])
    for part in 'AB':
        X=goldmix(r,l['ext']) if part=='A' else [clean(e) for e in l['ext']]; F=full(X);B=int(.45*size(F))
        arms={'ghép-short':run(X,B,1,'short'),'giữ-short':run(X,B,0,'short')}
        if part=='A': arms|={'ghép-long':run(X,B,1,'long'),'giữ-long':run(X,B,0,'long'),'đủ':F}
        C={}
        for k,M in arms.items():
            n=render(M); C[n]=C[n] if n in C else read(r,n); o[part+'|'+k]=(C[n],derivable(M,r),size(M))
        if part=='A': X4=[sum(X[i:i+5],[]) for i in range(0,20,5)];n=rewrite(r,X4,len(render(run(X,B,0,'short'))));o['A|llm']=(read(r,n),None,len(n))
    return o
with ThreadPoolExecutor(2) as ex:
    O=[]
    with open(sys.argv[3]+'.part','w') as g:
        for i,o in enumerate(ex.map(one,L)): O.append(o);g.write(json.dumps(o,ensure_ascii=False)+'\n');g.flush();print(i,round(time.time()-t),flush=True)
    for o,a in zip(O,ex.map(lambda l:direct(D[l['id']]),L)): o['đọc thẳng']=(a,None,0)   # lượt riêng: num_ctx khác
    open(sys.argv[3],'w').write(''.join(json.dumps(o,ensure_ascii=False)+'\n' for o in O));print('xong',round(time.time()-t),flush=True)
