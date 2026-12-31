import re,json,sys
from pathlib import Path
from collections import Counter
for d in sorted(Path('.pilot47').glob('*-*')):
    ll=d/'out/llm_requests.jsonl'
    if not ll.exists():continue
    print(d.name)
    events=[]
    for l in ll.read_text().splitlines():
        a=json.loads(l)
        s=str(a['output'])
        tool=next((x for x in ['get_logs','get_traces','read_traces','rollback_tool','NL2Kubectl','submit','Final Answer','kubectl patch','kubectl get','kubectl describe'] if x.lower() in s.lower()),'other')
        events.append(tool)
    print(Counter(events),events[-4:])
    text=(d/'episode.log').read_text(errors='replace')
    print({s:text.count(s) for s in ['No more actions','Rolled back the previous','agent_error','BudgetExceeded','RuntimeError','ERROR','Error executing kubectl','maximum','Failed to get supported params','Error during rollback','Validation result:', 'max iterations','Traceback','error code','429','context_length_exceeded','PermissionError','Unknown','Unsupported','Refused','rejected','Rejected','denied','Tool Output'] if s in text})
