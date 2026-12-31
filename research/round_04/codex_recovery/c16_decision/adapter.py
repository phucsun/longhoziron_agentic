"""Offline test, no execution of any kubectl command except patch --local."""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from robust import choose
s=here.parent/'parent13/component.py'
sys.path.insert(0,str(s.parent))
# Reuse audited offline shims, class definitions and local patch transport.
exec(compile(s.read_text().split('stack=ActionStack()')[0],str(s),'exec'))
class DecisionRollback(RollbackTool):
    def _run(self,argument):
        if not self.action_stack.peek():return 'empty'
        obj,rv,root,u,Q,reader=self.context
        live=[int(obj['data'][j]) for j in 'ABC'[:len(u)+1]]
        patch,c,a=choose(root,live,u,Q,2,reader)
        self.queries=a
        if not c:return 'unresolved'
        try:self.result=patch_local(obj,{'ABC'[j]:v for j,v in patch.items()},rv,False)
        except RuntimeError:return 'conflict'
        # Do not acknowledge undo until external validation.
        return 'pending validation'
for x,r in zip(map(json.loads,open('evidence.jsonl')),map(json.loads,open('robust.jsonl'))):
    if x['split']!='fresh' or x['i']>=932012:continue
    for stale in (True,False):
        stack=ActionStack();stack.clear()
        stack.push(RollbackNode(action='fixture',rollback=[]))
        tool=DecisionRollback(stack,StratusAgentConfig())
        obj=dict(apiVersion='v1',kind='ConfigMap',metadata=dict(name='test',uid='demo-uid',resourceVersion='3'),data=dict(D='external',**dict(zip('ABC',map(str,x['v'])))))
        tool.context=obj,'2' if stale else '3',x['root'],x['u'],x['archive'],x['answers'].__getitem__
        msg=tool._run('undo')
        assert msg==('unresolved' if not r['cert'] else 'conflict' if stale else 'pending validation')
        if msg=='pending validation':
            assert tool.result['data']['D']=='external'
            assert [int(tool.result['data'][k]) for k in 'ABC'[:len(x['v'])]]==x['truth']
        assert stack.peek()
        print(json.dumps(dict(i=x['i'],stale=stale,queries=tool.queries,status=msg)))
