from pathlib import Path
import json,sqlite3,datetime
base=Path('.pilot47')
print(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'))
if (base/'batch.db').is_file():
    db=sqlite3.connect('file:.pilot47/batch.db?mode=ro',uri=True)
    print(db.execute('SELECT episode,state,count(*),sum(nano)/1e9 FROM calls GROUP BY episode,state').fetchall())
for d in sorted(base.glob('*-*')):
    if not d.is_dir() or (d/'evaluator.json').exists():continue
    log=d/'episode.log'
    s=log.read_text(errors='ignore') if log.exists() else ''
    print(d.name,'pulled',len((d/'pull.log').read_text().splitlines()) if (d/'pull.log').exists() else 0,'phase',[(i,s.count(i)) for i in ['Setting up OpenEBS','observe','test-social-network','Session ID:','Validation result:', 'Traceback (','EXECUTION COMPLETE'] if i in s])
    f=d/'out/recovery_trace.jsonl'
    if f.exists(): print([json.loads(x)['stage'] for x in f.read_text().splitlines() if x.endswith('}')])
