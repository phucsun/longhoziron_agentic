from pathlib import Path
h=Path(__file__).parent
s=(h.with_name('pre47')/'paid.sh').read_text()
s=s.replace('.runtime47','.runtime48').replace('pre47','pre48').replace('PILOT47','PILOT48').replace('.pilot47','.pilot48').replace('stratus47-','stratus48-').replace('PYTHONPATH=$P:', 'PYTHONPATH=$Q:$P:').replace('--max-tokens 100000','--max-tokens 300000').replace('id=$scenario-$mode','id=r48-$scenario-$mode').replace('$B/official-','$B/r48-official-')
s=s.replace('sha256sum -c --quiet "$Q/production.sha256"','sha256sum -c --quiet "$Q/../pre47/paid.sha256"')
s=s.replace(' python -B -c \'from stratus.runtime_guardrails import PilotBatch;PilotBatch.create()\'', ''' cp -n "$D/.pilot47/batch.db" "$B/batch.db"
 cmp "$D/.pilot47/batch.db" "$B/batch.db"''')
s=s.replace(' mkdir "$d" "$d/audit"', ''' mkdir "$d"
 terminal(){
    rc=$?
    if [[ -n ${pid:-} ]]; then kill "$pid" 2>/dev/null || true; fi
    python -B "$Q/terminal.py" "$d" "$rc"
 }
 trap terminal EXIT
 mkdir "$d/audit"''').replace(""" trap 'kill "$pid" 2>/dev/null || true' EXIT""",'')
s=s.replace(' if [[ -s $d/evaluator.json ]]; then',' if [[ -s $d/evaluator.json && -s $d/terminal.json ]] && grep -q \'"exit": 0\' "$d/terminal.json"; then')
s=s.replace('exec 9>', '''python -B -c 'from stratus.runtime_guardrails import PilotBatch as P
with P._db() as c:
 assert c.execute("SELECT count(*), sum(nano) FROM calls WHERE episode=?",("official-original",)).fetchone()==(32,37990000)'
exec 9>''')
s=s.replace(' test -s "$d/out/feed" && test -s "$d/out/llm_requests.jsonl"',' test -s "$d/out/feed"\n test -s "$d/out/llm_requests.jsonl"\n grep -q POD_RBAC_VERIFIED "$d/episode.log"')
s=s.replace(' run_one official original\n run_one official ours',' run_one official original\n run_one official ours')
(h/'paid.sh').write_text(s)
s=s.replace('B=$D/.pilot48','B=/tmp/guard48-rehearsal').replace('stratus48-','stub48-').replace('python -B -u "$Q/secure.py" run','API_KEY_AGENTS=stub API_KEY_TOOLS=stub python -B -u "$Q/replay.py"').replace('920s API_KEY','920s env API_KEY').replace(' run_one official original',' run_one aba ours').replace(' run_one official ours','')
(h/'offline.sh').write_text(s)
