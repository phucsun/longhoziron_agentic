from pathlib import Path
import csv,sys,json,hashlib
here=Path(__file__).resolve().parent
base=here.parents[3]/'.venv-pc17/official21'
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('index method run success valid_submission steps TTM_s runtime_s llm_calls ollama_tokens tool_requests nl_kubectl rollback_calls nonempty verified retained'.split())
for i in range(1,8):
    for method in ('original','ours'):
        if method=='ours' and i not in (2,3,5):continue
        name='original05' if i==1 else f'{method}task{i}'
        m=json.loads((here/(name+'.checkpoint.json')).read_text())
        assert m['complete'] and m['official']==m['evaluator']
        for f,h in m['sha256'].items():assert hashlib.sha256((base/name/f).read_bytes()).hexdigest()==h
        records=list(map(json.loads,(here/(name+'.jsonl')).read_text().splitlines()))
        assert m['official']==[r['results'] for r in records if r['kind']=='official']
        assert records[0]['method'].lower()==method
        assert m['task']==json.loads((here/'inventory.json').read_text())['aiopslab'][i-1]['id']
        e=m['events']
        y=m['official'][0]
        commands=sum(' - INFO - Executing command: kubectl ' in line for line in (base/name/'raw.log').open(errors='replace'))
        w.writerow([i,method,name,int(y['success']),int(m['submission']=='SubmissionStatus.VALID_SUBMISSION'),y['steps'],round(y['TTM'],2),round(m['last']-m['first'],2),e['llm'],m['usage']['total_tokens'],e['tool'],commands,e.get('rollback',0),m['nonempty_rollback_calls'],e.get('verified',0) if method=='ours' else '',e.get('retained',0) if method=='ours' else ''])
