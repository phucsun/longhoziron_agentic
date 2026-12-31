from pathlib import Path
import shutil
q=Path(__file__).resolve().parent
p=q.with_name('pre46')
src=q.parents[1]/'supporting/stratus/src/src/stratus'
dst=Path('.runtime47/stratus')
shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__'))
f=dst/'runtime_guardrails.py'
s=f.read_text().replace('limit = 20_000_000_000','batch_limit = 8_000_000_000\n    limit = min(batch_limit - 6_000_000_000, 2_000_000_000)').replace('ledger.max_usd != 20','ledger.max_usd != 2').replace('--max-usd 20','--max-usd 2')
s=s.replace('            if total + self.maximum > self.limit:', '''            if total + self.maximum > self.batch_limit or total + self.maximum > self.limit:''')
s=s.replace('"completion_tokens": completion_tokens,','''"completion_tokens": completion_tokens,
                    "cached_input": ((usage.get("prompt_tokens_details") or {}).get("cached_tokens") if isinstance(usage, dict) else None),''')
s=s.replace('                data = response.json()', '''                data = response.json()
                if data.get("model", self.model) != self.model:
                    raise BudgetExceeded("provider model mismatch")''')
f.write_text(s)
(q/'runtime.diff').write_text(''.join(__import__('difflib').unified_diff((src/f.name).read_text().splitlines(True),s.splitlines(True))))
(q/'test.py').write_text((p/'test_budget46.py').read_text().replace('100000,20','100000,2').replace('100000,21','100000,8').replace('    PilotBatch.create()', '    assert PilotBatch.batch_limit==8*10**9 and PilotBatch.limit==2*10**9\n    PilotBatch.create()'))
s=(p/'pilot.sh').read_text().replace('S=$D/research/round_04/supporting/stratus/src/src','S=$D/.runtime47\nQ=$D/research/round_04/codex_recovery/pre47').replace('.pilot46','.pilot47').replace('stratus46-','stratus47-').replace('--max-usd 20','--max-usd 2').replace('PILOT46','PILOT47')
s=s.replace('sha256sum -c --quiet "$P/freeze.sha256"','sha256sum -c --quiet "$P/freeze.sha256"\nsha256sum -c --quiet "$Q/overlay.sha256"')
(q/'offline.sh').write_text(s.replace('B=$D/.pilot47','B=/tmp/guard47-rehearsal').replace('stratus47-','stub47-').replace('-m stratus.main','"$P/replay46.py"').replace('run_one official original','run_one aba ours').replace(' run_one official ours','').replace('key=$PILOT47_KEY','key=stub'))
s=s.replace('key=$PILOT47_KEY','key=unused').replace(' && -n ${PILOT47_KEY:-}','').replace(' API_KEY_AGENTS="$key" API_KEY_TOOLS="$key" timeout -k 15s 920s python -B -u -m stratus.main',' timeout -k 15s 920s python -B -u "$Q/secure.py" run')
(q/'paid.sh').write_text(s)
