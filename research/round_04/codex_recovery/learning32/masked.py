"""Only predict hidden factual outputs. No twin labels."""
from public import *
from cnp import pack,train_model,objective
import time
def hidden(train):
    pairs=[w for w in train if len(w)==2]
    for w in pairs:
        for i in range(2):yield [w[i]],*w[1-i],.5/len(pairs)

def calibrate(train,w):
    # Fixed count transition baselines. Empty cells back off to all offsets.
    x,y=min(w,key=lambda t:(abs(2-t[0]),t))
    pairs=[(c[0][1],v) for c,t,v,_ in hidden(train) if t-c[0][0]==2-x]
    exact=[v for z,v in pairs if y==z]
    offsets=[v-z for z,v in pairs]
    return dist(exact or [max(0,min(4,y+v)) for v in offsets])

out=Path('r2')
out.mkdir(exist_ok=True)
for g,tr,ids,test in folds():
    for label in ('12','36','all'):
        path=out/f'{g}-{label}.json'
        if path.exists():continue
        data=tr if label=='all' else tr[:int(label)]
        records=[dict(table=calibrate(data,w)) for w in test]
        durations={}
        for method,rel,res in [('hide',0,0),('hideX',1,0),('hideD',0,1),('hideXD',1,1)]:
            training=pack(hidden(data),rel,res)
            testing=pack([(v,2,0,0) for v in test],rel,res)
            anchor=pack([([min(v,key=lambda z:(abs(z[0]-2),z))],2,0,0) for v in test],rel,res)
            start=time.process_time()
            preds=[]
            nearest=[]
            for seed in range(5):
                p=train_model(training,seed)
                preds.append(objective(p,testing)[1])
                nearest.append(objective(p,anchor)[1])
            durations[method]=time.process_time()-start
            for i,r in enumerate(records):
                for s,pr in enumerate(preds):r[method+str(s)]=pr[i]
                r[method]=np.mean(preds,axis=0)[i]
                r[method+'One']=np.mean(nearest,axis=0)[i]
        path.open('x').write(json.dumps([ids,records,durations],default=lambda x:x.tolist()))
