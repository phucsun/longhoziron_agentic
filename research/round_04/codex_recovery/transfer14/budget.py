"""Offline policy calculator. Does not send requests or enable a provider."""
from pathlib import Path
import json,sys
cfg=json.loads(Path(__file__).with_name('pilot.json').read_text())
assert not cfg['paid_enabled'] and not cfg['campaign_usd']
def micros(i,o):
    if not (type(i)==type(o)==int and i>=0 and o>=0):raise ValueError()
    return (5*i+1)//2+10*o
limit=micros(6000,800)*4
if __name__=='__main__':
    print('ceiling',limit,[n*1000000//limit for n in (5,10,20)])
    if len(sys.argv)>1:
        # one final cumulative crew metric per episode, never sum intermediate snapshots
        seen=set()
        for record in map(json.loads,open(sys.argv[1])):
            key=record['episode']
            if key in seen:raise ValueError('duplicate episode')
            seen.add(key)
            print(key,micros(record['prompt_tokens'],record['completion_tokens'])/1e6)
