from pathlib import Path
import json,sys
for i in sys.argv[1:]:
 d=Path('/tmp/lhai45')/i
 rows=[]
 for raw in open(d/'try2/feed'):
    if '"user-service"' not in raw:continue
    try:r=json.loads(raw)
    except json.JSONDecodeError:continue
    ref=r.get('objectRef',{})
    if ref.get('name')!='user-service' or ref.get('resource')!='services' or r['verb'] not in ['create','update','patch'] or 'dryRun' in r['requestURI']:continue
    obj=r.get('responseObject',{})
    if not obj.get('spec'):continue
    meta=obj['metadata']
    entry=[r['stageTimestamp'],r['verb'],r['user']['username'],meta['uid'],meta['resourceVersion'],obj['spec']['ports'],r.get('requestObject') if r['verb']=='patch' else None]
    rows.append(entry)
    print(i,*entry[:5],entry[5][0]['targetPort'],str(entry[6])[:55])
 for f in d.glob('try2/llm_requests.jsonl'):
    for line in open(f):
        o=json.loads(line); assert o['model']=='mock/no-network'
        print(i,str(o['output'])[:80])
