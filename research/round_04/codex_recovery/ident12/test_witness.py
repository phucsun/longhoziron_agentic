from witness import *
from copy import deepcopy
def obj(k,uid,parent):
    return dict(kind=k,metadata=dict(uid=uid,resourceVersion='8',generation=3,ownerReferences=[dict(controller=True,uid=parent)]),spec=dict(replicas=1),status=dict(replicas=1,observedGeneration=3,updatedReplicas=1,readyReplicas=1,availableReplicas=1,conditions=[dict(type='Ready',status='True')]))
a=obj('Deployment','d',None)
r=obj('ReplicaSet','r','d');p=obj('Pod','p','r')
for fn in [None,lambda b,r,p:b['metadata'].update(uid='other'),lambda b,r,p:b['metadata'].update(generation=4),lambda b,r,p:b['status'].update(observedGeneration=2),lambda b,r,p:b['metadata'].update(resourceVersion='9'),lambda b,r,p:b['status'].update(availableReplicas=0),lambda b,r,p:r['metadata'].update(ownerReferences=[]),lambda b,r,p:p['status'].update(conditions=[]),lambda b,r,p:p['metadata'].update(deletionTimestamp='z')]:
    b,y,z=deepcopy((a,r,p))
    if fn:fn(b,y,z)
    assert (evidence(a,b,[y,z],'d',3,1)=='observed_complete')==(fn is None)
print('9 observation fixtures OK')
