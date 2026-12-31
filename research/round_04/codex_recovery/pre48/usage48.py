"""Reconcile recorded usage against batch reservations without making a request."""
from pathlib import Path
import json,os
from stratus.runtime_guardrails import PilotBatch
base=Path(os.environ['STRATUS_BATCH_LEDGER']).parent
print(PilotBatch.status())
with PilotBatch._db() as db:
    for (episode,) in db.execute("SELECT id FROM episodes"):
        rows=list(db.execute("SELECT id,state,nano FROM calls WHERE episode=?",(episode,)))
        ledger=(base.with_name(".pilot47") if episode=="official-original" else base)/episode/'out'/'llm_requests.jsonl'
        events=[json.loads(x) for x in ledger.read_text().splitlines()] if ledger.exists() else []
        recorded={e['request_id']:e['usage'] for e in events}
        usage=[recorded[i] for i,state,c in rows if state=='usage' and i in recorded]
        inp=sum(x['prompt_tokens'] for x in usage)
        out=sum(x['completion_tokens'] for x in usage)
        charged=sum(x[2] for x in rows)
        matched=(len(events)==len(recorded)==len(usage)==len(rows) and charged==400*inp+1600*out)
        print(episode,dict(requests=len(rows),input=inp,output=out,committed_or_reserved_USD=charged/1e9,
            reconciled=matched,checkpoint=(base/episode/'evaluator.json').exists()))
