"""Audit copied deployments after expiry of the preflight /tmp paths. No calls."""
from pathlib import Path
import hashlib,json,sqlite3,subprocess
h=Path(__file__).resolve().parent
root=Path('.pilot48')
db=sqlite3.connect('file:.pilot48/batch.db?mode=ro',uri=True)
manifest=(h.with_name('pre46')/'freeze.sha256').read_text().splitlines()
rows=[json.loads(x) for x in (h/'results.jsonl').read_text().splitlines()]
assert len({r['episode'] for r in rows})==len(rows)==8
for r in rows:
 d=root/r['episode']
 subprocess.run(['sha256sum','-c','--quiet',str(d/'audit.sha256')],check=True)
 for line in manifest:
    expected,f=line.split('  ',1)
    for prefix in ('/tmp/lhai45/a/lab/','/tmp/lhai-stratus44/aiopslab-run/'):
        f=f.replace(prefix,str(d/'lab')+'/')
    assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==expected,f
 ref=d.with_name(d.name.rsplit('-',1)[0]+'-original')
 assert (d/'out/initial.json').read_bytes()==(ref/'out/initial.json').read_bytes()
 e=json.loads((d/'evaluator.json').read_text())
 assert e['results']['success']==r['success'] and e['session_id']==r['session']
 assert 'submit(' in e['trace'][-2]['content']
 assert r['rbac'] and not r['pod_denials']
 print(d.name,len(manifest),'hashes OK',r['reason'],r['success'])
print(db.execute('SELECT state,count(*),sum(nano) FROM calls GROUP BY state').fetchall())
