"""Read only complete records. Missing evaluator output stays unscored."""
import json,sys,collections,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[4]/'.venv-pc17/official21'
for run in sys.argv[1:]:
    assert run.isalnum()
    d=root/run
    assert d.is_dir()
    path=d/'events.jsonl'
    records=[json.loads(s) for s in path.read_bytes().splitlines(True) if s.endswith(b'\n')] if path.exists() else []
    counts=collections.Counter(x['kind'] for x in records)
    usage={k:sum(x[k] for x in records if x['kind']=='llm') for k in ('prompt_tokens','completion_tokens','total_tokens')}
    calls=[x['depth'] for x in records if x['kind']=='rollback']
    official=[x['results'] for x in records if x['kind']=='official']
    print(json.dumps(dict(run=run,events=counts,usage=usage,nonempty_rollback_calls=sum(n>0 for n in calls),
        official=official or None,first=records[0]['time'] if records else None,last=records[-1]['time'] if records else None,
        sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (path,d/'raw.log') if f.exists()})))
