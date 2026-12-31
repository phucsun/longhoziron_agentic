import json,tarfile,hashlib
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
base=here.parents[3]/'.venv-pc17/official21'
manifest={}
with tarfile.open(here/'kind22.tar.gz','x:gz') as tar:
    for folder in ('script22','canonical22'):
        group=sorted((base/folder).glob('*-*-*-*'))
        assert len(group)==(12 if folder=='script22' else 6)
        for d in group:
            ev=list(map(json.loads,(d/'trace.jsonl').read_text().splitlines()))
            assert ev[-1]['kind']=='finished'
            counts=Counter(e['kind'] for e in ev)
            if folder=='canonical22':assert counts['verified']==2 and not counts['retained']
            if 's22-ours' in d.name:assert counts['unverified_write']==counts['retained']==counts['verified']==1
            manifest[d.name]=counts
            for pat in ('*.json','trace.jsonl','raw.log','SHA256SUMS','kubectl_states/*.yaml'):
                for f in d.glob(pat):
                    if f.is_file():tar.add(f,arcname=str(f.relative_to(base)))
    for f in ('script22/dry22.json','script22/get22.json'):tar.add(base/f,arcname=f)
with (here/'counts22.json').open('x') as f:json.dump(manifest,f,indent=2)
print('verified',len(manifest))
