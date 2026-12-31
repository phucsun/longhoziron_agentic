"""Read-only trace reducer. Run from project root. Never export prompts or tool payloads."""
from pathlib import Path
from datetime import datetime, timezone
import csv,json,re

def lines(p):
    return [json.loads(l) for l in p.open()] if p.is_file() else []

def role(r):
    prompt=r['input']['messages'][0]['content'][:200]
    return next((x for x in ('rollback','diagnosis','mitigation') if f'sre_{x}_agent' in prompt),'tool/reflection')

def classify(r):
    s=str(r['output'])
    act=re.search(r'(?im)^Action:\s*([^\n]+)',s)
    if act:
        return next((k for k in ('rollback_tool','get_traces','read_traces','get_logs','submit','NL2Kubectl') if k.lower() in act[1].lower()),'other action')
    if 'Final Answer:' in s:return 'final answer'
    return next((f'generated {x}' for x in ['get','patch','describe','logs','scale','rollout'] if 'kubectl '+x in s),'other output')

def main():
    allrows={}
    reduced={}
    for d in sorted(Path('.pilot48').glob('r48-*')):
        case=d.name[4:]
        out=d/'out'
        result=json.loads((d/'evaluator.json').read_text())
        terminal=json.loads((d/'terminal.json').read_text())
        assert terminal['session']==result['session_id'] and 'submit(' in result['trace'][-2]['content']
        start=result['start_time']
        def sec(t):return round(t-start,3)
        events=[]
        rows=allrows[case]=lines(out/'llm_requests.jsonl')
        attempt=0
        prev=None
        for i,r in enumerate(rows,1):
            rr=role(r)
            if rr=='rollback' and prev!='rollback':attempt+=1
            y=str(r['output']).lower()
            events.append(dict(at_s=sec(r['timestamp']),request=i,stage=rr,attempt=attempt,action=classify(r),
                mentions=[k for k in ('user-service','user-mongodb','social-graph','mongodb','nginx','compose','9090','9999','targetport','connection refused') if k in y]))
            prev=rr
        for f in sorted((d/'lab/trace_output').glob('traces_*.csv')):
            with f.open() as stream:
                n=sum(1 for _ in csv.reader(stream))-1
            events.append(dict(at_s=sec(int(f.stem.split('_')[-1])),trace_export_rows=n,clock='filename second'))
        for e in lines(out/'recovery_trace.jsonl'):
            events.append(dict(at_s=sec(e['timestamp']),adapter=e['stage'],rv=e.get('rv')))
        for l in (out/'feed').open():
            if not any(w in l for w in ['user-service','agent46','external46']): continue
            e=json.loads(l)
            ref=e.get('objectRef',{})
            if (e['stage']!='ResponseComplete' or e['verb'] not in ('patch','update') or ref.get('subresource')
                    or 'dryRun' in e['requestURI'] or not 200<=e['responseStatus']['code']<300):continue
            actor=e['user']['username'].split(':')[-1]
            if actor not in ('agent46','external46','kubernetes-admin'):continue
            if actor=='kubernetes-admin' and (ref.get('name')!='user-service' or ref.get('resource')!='services'):continue
            name=ref['name']
            assert name in ('user-service','social-graph-service','user-mongodb')
            assert ref['resource'] in ('services','deployments')
            obj=e['responseObject']
            events.append(dict(at_s=sec(datetime.fromisoformat(e['stageTimestamp'].replace('Z','+00:00')).timestamp()),
                writer=actor,object=ref['resource']+'/'+name,rv=obj['metadata']['resourceVersion'],
                target_ports=[p['targetPort'] for p in obj['spec'].get('ports',[]) if isinstance(p.get('targetPort'),int)]))
        s=re.sub(r'\x1b\[[0-9;]*m','',(d/'episode.log').read_text(errors='replace'))
        ordered=[]
        for i,l in enumerate(s.splitlines(),1):
            for key in ['Using tool: rollback_tool','Pushed action onto stack:','Validation result:','Recovery refused','AIOpsLab worker did not stop']:
                if key in l:
                    ordered.append(dict(line=i,marker=key,validation_ok="'success': True" in l if key=='Validation result:' else None))
        events.append(dict(at_s=sec(result['end_time']),native_success=result['results']['success']))
        events.append(dict(at_s=sec(terminal['timestamp']),terminal=terminal['reason']))
        reduced[case]=dict(session=result['session_id'],start_utc=datetime.fromtimestamp(start,timezone.utc).isoformat(),
            time_order=sorted(events,key=lambda e:e['at_s']),log_order=ordered)
    pairs={}
    for c in ['official','independent','same','aba']:
        a,b=[allrows[c+'-'+m] for m in ('original','ours')]
        pairs[c]={k:next((i for i,(u,v) in enumerate(zip(a,b),1) if u[k]!=v[k]),None) for k in ('input','output')}
    first=[r[0] for r in allrows.values()]
    aggregate=dict(first_divergence=pairs,distinct_first_inputs=len({json.dumps(x['input'],sort_keys=True) for x in first}),
                   distinct_first_outputs=len({str(x['output']) for x in first}))
    print(json.dumps(dict(compare=aggregate,episodes=reduced),indent=2))
if __name__=='__main__':main()
