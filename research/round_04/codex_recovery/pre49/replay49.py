from pathlib import Path
import json,yaml,jsonpatch,datetime
from stratus.tools.mitigation.write_history_recovery import normalize,compile_patch,learner20
from canonical22 import delta,pointer
def reconstruct(label):
 d=Path('.pilot48/r48-'+label+'-ours/out')
 trace=list(map(json.loads,(d/'recovery_trace.jsonl').read_text().splitlines()))
 t=next(x for x in trace if x['stage']=='write_receipt')
 refused=next(x['timestamp'] for x in trace if x['stage']=='refused')
 b=yaml.safe_load(next((d/'kubectl_states').glob('*')).read_text())
 events=[]
 for l in (d/'feed').open():
    e=json.loads(l)
    if e.get('objectRef',{}).get('resource')!='deployments' or e['objectRef'].get('name')!=b['metadata']['name'] or e['verb'] not in ['patch','update'] or 'dryRun' in e['requestURI']: continue
    if e['user']['username'].endswith(':agent46'):events=[e]
    elif events and datetime.datetime.fromisoformat(e['stageTimestamp']).timestamp()<=refused:events.append(e)
 a=events[0]['responseObject']
 assert a['metadata']['uid']==t['uid']
 pre,after=map(lambda o:normalize(o['spec']),(b,a))
 fields=[pointer(path) for path,*_ in delta(pre,after,after)]
 ops=compile_patch('ours',t['uid'],t['rv'],after,pre,learner20.train())
 # Conditional reconstruction only. No invented status data.
 hyp={'spec':after,'metadata':{'uid':t['uid'],'resourceVersion':t['rv']}}
 assert jsonpatch.apply_patch(hyp,ops)['spec']==pre
 return dict(case=label,request=events[0]['requestObject'],spec_paths=fields,agent_rv=a['metadata']['resourceVersion'],receipt=t['rv'],status=[dict(time=e['stageTimestamp'],code=e['responseStatus']['code'],rv_input=e['objectRef'].get('resourceVersion'),level=e['level']) for e in events[1:]],conditional_ops=ops)
if __name__=='__main__':
 for label in ('independent','same'):print(json.dumps(reconstruct(label)))
