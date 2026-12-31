"""Exploratory after freeze. Never infer completeness from increasing RV alone."""
import json
from pathlib import Path
from copy import deepcopy
from adapter import plan,rv,uid,Unknown,need
def strict(b,l,aid,records,*,complete=False):
    need(complete,'requires independent stream completeness contract')
    ids=set()
    for e in records:
        need(e['auditID'] not in ids,'duplicate')
        ids.add(e['auditID'])
        ref=e['objectRef']
        need(ref['namespace']==b['metadata']['namespace'] and ref['name']==b['metadata']['name'],'scope')
        if e['auditID']==aid:
            need(e['requestObject'][0]==dict(op='test',path='/metadata/resourceVersion',value=rv(b)),'base unpinned')
        if ref.get('subresource')!='status':
            need(e['responseStatus']['code']==200,'unmodeled rejected program')
    ops,target,proof=plan(b,l,aid,records)
    need(ops[:2]==[dict(op='test',path='/metadata/'+k,value=l['metadata'][k]) for k in ('uid','resourceVersion')],'incorrect guard')
    return ops
if __name__=='__main__':
    d=json.loads(Path('.pilot49/remaining/dependent-semantic/evidence.json').read_text())
    b,l,aid=d['base'],d['pre'],d['aid']
    events=[e for e in d['events'] if int(e.get('responseObject',{}).get('metadata',{}).get('resourceVersion',0))<=int(rv(l))]
    ops=strict(b,l,aid,events,complete=True)
    assert len(ops)==4
    for mode in ('uid','suffix','missing','unknown','reject','duplicate','status','base'):
        E=deepcopy(events); L=deepcopy(l)
        w=next(x for x in E if x['user']['username']=='writer')
        if mode=='uid':L['metadata']['uid']='replacement'
        if mode=='suffix':L['metadata']['resourceVersion']='999999'
        if mode=='unknown':w['user']['username']='other'
        if mode=='reject':w['responseStatus']['code']=422
        if mode=='duplicate':E.append(w)
        if mode=='status':next(e for e in E if e['objectRef'].get('subresource')=='status' and e['responseStatus']['code']==200)['responseObject']['spec']['replicas']=1000
        if mode=='base':next(e for e in E if e['auditID']==aid)['requestObject'][0]['value']='0'
        try:strict(b,L,aid,E,complete=mode!='missing')
        except Unknown as ex:print(mode,str(ex))
        else:raise AssertionError(mode)
