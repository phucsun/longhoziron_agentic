from pathlib import Path
import json
here=Path(__file__).parent
def rows(name):
    r=json.loads((here/name).read_text())
    assert len({x['case'] for x in r})==len(r)
    return {x['case']:x for x in r}
old,new=rows('before.json'),rows('after.json')
assert len(old)==12 and set(new)=={x+'-ours' for x in ('independent','same','aba','shared-id')}
for case,row in new.items():
    assert row['uid']!=old[case]['uid']
    assert row['semantic'] and row['consistent'] and row['api']
    if case!='independent-ours':
        assert old[case]['consistent'] and not old[case]['semantic']
        assert old[case]['post']['ports'][0]['targetPort']==old[case]['target']['ports'][0]['targetPort']
        assert 'name' in old[case]['post']['ports'][0] and 'name' not in old[case]['target']['ports'][0]
for case,row in sorted((old|new).items()):
    assert row['semantic']==(row['post']==row['target'])
    print(case,row['api'],row['consistent'],row['semantic'])
assert not old['shared-none-ours']['api'] and old['shared-none-ours']['semantic']
