from pathlib import Path
import json,sys
from score import score
from verify import check
import policy
d=Path(sys.argv[1] if len(sys.argv)>1 else 'joined')
for c in ['L1','L2','C','multi','hot','quiet']:
    r,control=[json.loads((d/f'{c}-{a}-18.json').read_text()) for a in ['proposed','control']]
    check(r,policy,True)
    assert r['permissions'] and all(x[-1] for x in r['permissions'])
    result=score(r,control)
    print(c,result)
    assert result['ok'] and result['cert'] and not result['false']
