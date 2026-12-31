"""OpenAPI-derived identity for map lists. Keep lists atomic without a contract."""
from pathlib import Path
import json
from effects import Journal,policy
keys=json.loads(Path(__file__).with_name('list_keys.json').read_text())
def encode(value,path):
    ident=keys.get(path)
    if ident:
        if not isinstance(value,list):raise policy.Refusal('list-map schema violation')
        out={}
        for item in value:
            if any(k not in item for k in ident):raise policy.Refusal('unknown member identity')
            name=json.dumps([item[k] for k in ident],separators=(',',':'))
            if name in out:raise policy.Refusal('nonunique member identity')
            out[name]=encode(item,path+'/*')
        return out
    if isinstance(value,dict):return {k:encode(v,path+'/'+k) for k,v in value.items()}
    return value
def decode(value,path,live):
    if path in keys:
        # No invention of a missing member position. Admit only a subsequence of live.
        if not isinstance(live,dict) or not value.keys()<=live.keys():raise policy.Refusal('member needs a position')
        return [decode(value[k],path+'/*',live[k]) for k in live if k in value]
    if isinstance(value,dict):return {k:decode(v,path+'/'+k,live.get(k,{}) if isinstance(live,dict) else {}) for k,v in value.items()}
    return value
class Keyed:
    def __init__(self,inventory):
        self.kinds={o['uid']:o['kind'] for o in inventory}
        self.log=Journal([self.wrap(o) for o in inventory])
        self.order=self.log.order
        self.events=self.log.events
    def wrap(self,x):
        return dict(x,spec=encode(x['spec'],self.kinds[x['uid']]))
    def observe(self,event):self.log.observe(self.wrap(event))
    def goal(self,u,live,method,report):
        path=self.kinds[u]
        mapped=encode(live,path)
        goal=self.log.goal(u,mapped,method,report)
        return decode(goal,path,mapped)
