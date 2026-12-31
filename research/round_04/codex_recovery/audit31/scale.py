"""Paired medians. Fixed public inputs, never time a live environment or use its credentials."""
import gc,platform,statistics,time,tracemalloc
from collections import defaultdict
from pathlib import Path
from inputs import grid,build,workload
from engines import one_step,tree
from policy31 import agrees,materialize,compress,finite,order
from forensic import save

ARMS='A Ascan B enum scan grouped indexed FreqP FreqR Pfirst Rfirst OrderUniform OrderGuided depthDRD depthEnum'.split()

def prepare(bank,H,arm):
    if arm=='OrderUniform':
        return (),(),None,0
    prior=arm in ('FreqR','FreqP','Pfirst','Rfirst')
    checks=0
    ids=[]
    F=[]
    for vs in bank:
        n=0
        if arm not in ('A','Ascan'):
            for rows,u in H:
                for v in vs:
                    checks+=1
                    if (u is None or v[7]==u) and agrees(v,rows):
                        n+=1
                        break
                else:
                    if not prior:
                        break
        if arm in ('A','Ascan','FreqR','Pfirst','Rfirst') or n==len(H):
            ids.append(vs)
            F.append(n)
    index=None
    if arm=='indexed':
        index=defaultdict(list)
        for vs,n in zip(ids,F):
            for v in vs:
                for x,y in enumerate(v[:-1]):
                    index[x,y].append((v,1,1,1+n))
    return ids,F,index,checks

def evaluate(arm,prepared,h,rows,r,qs,err,b,read):
    ids,F,index,_=prepared
    if index is None:
        W=list(materialize(ids,F,h,rows,False))
        scanned=len(ids)*len(ids[0]) if ids else 0
    else:
        x,y,e=rows[0]
        hits=[v for z in range(max(0,y-e),min(6,y+e)+1) for v in index.get((x,z),())]
        scanned=len(hits)
        W=[w for w in hits if agrees(w[0],rows[1:])] if len(rows)>1 else hits
    size=len(W)
    if arm=='grouped':
        W=compress(W,r,qs)
    if arm.startswith('depth'):
        v=tree(W,r,qs,b,read,arm)
    elif arm.startswith('Order'):
        v=order(rows,W,r,qs,err,6,b,read,arm[5:].lower())
    elif arm in ('scan','grouped','indexed','Ascan'):
        v=one_step(W,r,qs,err,6,b,read)
    else:
        v=finite(W,r,qs,err,6,b,read,{'A':'B','FreqR':'freq','FreqP':'freq'}.get(arm,arm))
    return v,scanned,size,len(W)

cpu=time.process_time_ns
wall=time.perf_counter_ns
def runarm(arm,bank,groups,b,mem=False):
    gc.collect()
    if mem:
        tracemalloc.start()
    train=online=training_wall=latency=checks=scanned=size=used=0
    preds=[]
    for H,examples in groups:
        t,w=cpu(),wall()
        prep=prepare(bank,H,arm)
        train+=cpu()-t
        training_wall+=wall()-w
        checks+=prep[3]
        for rows,r,qs,err,answers,y in examples:
            if mem:
                gc.collect()
            trace=[]
            def read(q):
                assert q in qs and q not in trace and q!=r and len(trace)<b
                trace.append(q)
                return answers[q]
            t,w=cpu(),wall()
            out,n,m,f=evaluate(arm,prep,len(H),rows,r,qs,err,b,read)
            online+=cpu()-t
            latency+=wall()-w
            scanned+=n
            size+=m
            used+=f
            preds.append((out,y,tuple(trace)))
        del prep
    peak=None
    if mem:
        peak=tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    result=dict(train_us=train/1e3/len(groups),train_wall=training_wall/1e3/len(groups),
                us=online/1e3/len(preds),wall_us=latency/1e3/len(preds))
    return preds,result,dict(checks=checks/len(groups),scanned=scanned/len(preds),
                              consistent=size/len(preds),input_rows=used/len(preds),extra_kib=peak/1024 if peak else 0)

def experiment(c,rows,times):
    groups=workload(c)
    trial=[]
    for _ in range(3):
        gc.collect()
        t,w=cpu(),wall()
        bank,total=build(c)
        trial.append(((cpu()-t)/1e3,(wall()-w)/1e3))
        del bank
    gc.collect()
    tracemalloc.start()
    bank,total=build(c)
    resident,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    cold,coldwall=map(statistics.median,zip(*trial))
    arms=[m for m in ARMS if not (m.startswith('depth') and c.label.startswith('archive'))]
    med=defaultdict(list)
    baseline={}
    for i in range(3):
        order0=arms if i==0 else arms[::-1] if i==1 else arms[5:]+arms[:5]
        for m in order0:
            preds,res,_=runarm(m,bank,groups,c.budget)
            assert baseline.setdefault(m,preds)==preds
            med[m].append(res)
            times.append(dict(cell=c.label,arm=m,rep=i,build_us=trial[i][0] if m!='OrderUniform' else 0,**res))
    assert all(baseline[m]==baseline['B'] for m in ['enum','scan','grouped','indexed','FreqP']), c
    delta=[(x,z) for x,z in zip(baseline['A'],baseline['Ascan']) if x!=z]
    if delta:
        assert c.label.startswith('archive') and all(x[:2]==z[:2] for x,z in delta)
        print('A floating ties vs scan',delta)
    if 'depthDRD' in baseline:
        assert baseline['depthDRD']==baseline['depthEnum']
        if c.budget<=1:
            assert baseline['depthEnum']==baseline['B']
    for m in arms:
        preds,_,stats=runarm(m,bank,groups,c.budget,True)
        assert preds==baseline[m]
        s={k:statistics.median(row[k] for row in med[m]) for k in res}
        n=len(preds)
        right=sum(a==y for a,y,q in preds)
        wrong=sum(a is not None and a!=y for a,y,q in preds)
        probes=sum(len(q) for a,y,q in preds)
        if not c.label.startswith('archive'):
            assert not wrong
        uses=m!='OrderUniform'
        build_us=cold if uses else 0
        # Cold bank plus incremental peak, upper bound for this algorithm's Python allocations.
        bound=max(peak if uses else 0,(resident if uses else 0)+stats['extra_kib']*1024)
        training=m not in ('OrderUniform','A','Ascan')
        amort={f'cpu_{d}':s['us']+(build_us+s['train_us'])/d for d in (1,10,100)}
        rows.append(dict(cell=c.label,syntax=total,programs=len(bank),variables=c.variables,stages=c.stages,
                    windows=c.history,budget=c.budget,arm=m,n=n,ok=right,wrong=wrong,probes=probes,
                    accuracy=right/n,coverage=(right+wrong)/n,risk=wrong/(right+wrong) if right+wrong else '',
                    assignments=sum(map(len,bank)) if uses else 0,
                    source_rows=sum(len(v)+int(u is not None) for H,_ in groups for v,u in H)/len(groups) if training else 0,
                    calibration=0,build_us=build_us,build_wall=coldwall if uses else 0,
                    bank_kib=resident/1024 if uses else 0,peak_bound_kib=bound/1024,**s,**stats,**amort))
    print(c.label,len(bank),len(bank[0]),'ok/probes B vs depth',
          [(row['ok'],row['probes']) for row in rows if row['cell']==c.label and row['arm'] in ('B','depthEnum')],flush=True)

if __name__=='__main__':
    print(platform.python_version(),platform.system(),platform.machine())
    rows,times=[],[]
    for c in grid():
        experiment(c,rows,times)
    save('scale.csv',rows)
    save('timing.csv',times)
