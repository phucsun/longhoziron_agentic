"""Checkpoint a finished process. Preserve incomplete and unscored attempts."""
from pathlib import Path
import json,sys,hashlib,subprocess,collections,shutil
here=Path(__file__).resolve().parent
base=here.parents[3]/'.venv-pc17/official21'
i=int(sys.argv[1])
assert i in (2,3,5)
name=f'ourstask{i}'
task=json.loads((here/'inventory.json').read_text())['aiopslab'][i-1]['id']
d=base/name
info=json.loads(subprocess.check_output([sys.executable,here/'check22.py',name]))
records=[json.loads(s) for s in (d/'events.jsonl').read_text().splitlines()]
assert records[0]['task']==task and records[0]['method']=='Ours'
scores=[x['scores'] for x in records if x['kind']=='evaluated']
final=[x for x in records if x['kind']=='official']
complete=bool(final and records[-1]['kind']=='finished' and scores==info['official'])
info.update(task=task,complete=complete,evaluator=scores,submission=(final[0]['state'] if final[0]['state'] in ('SubmissionStatus.VALID_SUBMISSION','SubmissionStatus.INVALID_SUBMISSION') else 'NO_VALID_SUBMISSION') if final else None,
  limits=collections.Counter(x['role'] for x in records if x['kind']=='limit'),
  tools=collections.Counter(x['name'] for x in records if x['kind']=='tool'))
dest=here/(name+'.jsonl')
if not dest.exists():shutil.copyfile(d/'events.jsonl',dest)
assert hashlib.sha256(dest.read_bytes()).hexdigest()==info['sha256']['events.jsonl']
with (here/(name+'.checkpoint.json')).open('x') as f:json.dump(info,f,indent=2)
print(task,complete,scores)
if not complete:sys.exit(2)
