"""Post hoc DEV only. Remove repeated input schedules before transferring syntax."""
from dev import *
from stream import constrain,snapshot

def reset_ablation(i,mode):
    (hist,rows,r,k),meter,_=factual28(i)
    pool=GRAMMAR
    def same(old):
        if mode=='exact':
            return snapshot(old)==snapshot(rows)
        if mode=='inputs':
            return [x for x,y,_ in old]==[x for x,y,_ in rows]
        if mode=='disjoint':
            return bool({x for x,y,_ in old}&{x for x,y,_ in rows})
        return False
    for j in range(i):
        (past,xs,_,_),f,_=factual28(j)
        if mode!='no_training':
            for h in past:
                if not same(h):
                    pool=constrain(pool,snapshot(h),k)
        if not same(xs):
            pool=constrain(pool,snapshot(xs),k,f(0) if available(j) else None)
    if mode!='no_training':
        for h in hist:
            if not same(h):pool=constrain(pool,snapshot(h),k)
    ans=no_probe(pool,project(rows),r,k,lambda:meter(0))[0]
    return ans

def run():
    table=[]
    for i in sorted(ids):
        row={'id':i}
        for m in ('full','exact','inputs','disjoint','no_training'):
            row[m]=reset_ablation(i,m)
        row['goal']=str(load28(i,'twin')['goal']['y'])
        table.append(row)
    with open('transfer.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(table[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(table)
    for m in list(table[0])[1:-1]:
        print(m,sum(z[m]==z['goal'] for z in table),[z['id'] for z in table if z[m]!=z['full']])
if __name__=='__main__':run()
