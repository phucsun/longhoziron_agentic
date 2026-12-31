from public import *
from cnp import *
import time
out=Path('r1')
out.mkdir(exist_ok=True)
for g,tr,ids,test in folds():
    for label in ('12','36','all'):
        path=out/f'{g}-{label}.json'
        if path.exists():continue
        data=tr if label=='all' else tr[:int(label)]
        ref=fit(data)
        records=[ref(w)|empirical(data,w) for w in test]
        durations={}
        for method,rel,res in [('cnp',0,0),('xcenter',1,0),('delta',0,1),('both',1,1)]:
            training=pack(episodes(data),rel,res)
            testing=pack([(v,2,0,0) for v in test],rel,res)
            start=time.process_time()
            preds=[]
            for seed in range(5):
                p=train_model(training,seed)
                preds.append(objective(p,testing)[1])
            durations[method]=time.process_time()-start
            for i,r in enumerate(records):
                for s,pr in enumerate(preds):r[method+str(s)]=pr[i]
                r[method]=np.mean(preds,axis=0)[i]
        path.open('x').write(json.dumps([ids,records,durations],default=lambda x:x.tolist()))
        print(path,flush=True)
