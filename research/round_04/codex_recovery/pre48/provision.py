"""Resume only pre-start image provisioning. No existing session may be restarted."""
from pathlib import Path
s=Path(__file__).with_name('launch.sh').read_text()
a=s.index(' test ! -e "$d"')
b=s.index(' terminal(){')
s=s[:a]+''' reuse=0
 if test -e "$d"; then
   test ! -e "$d/episode.log"
   test ! -e "$d/lab"
   test -f "$d/pull.log"
   test -z "$(ls -A "$d/out")"
   python -B - "$d" "$id" <<'PYTHON'
from stratus.runtime_guardrails import PilotBatch
from pathlib import Path
import sys,json
d=Path(sys.argv[1])
r=json.loads((d/'terminal.json').read_text())
assert r['session'] is None and r['exit']==123 and r['reason']=='infrastructure_error'
assert sys.argv[2] not in PilotBatch.status()['episodes']
assert 'TLS handshake timeout' in (d/'pull.log').read_text()
PYTHON
   mkdir "$d/provisioning-1"
   cp "$d/terminal.json" "$d/audit.sha256" "$d/pull.log" "$d/provisioning-1/"
   reuse=1
 fi
 python -B -c 'from stratus.runtime_guardrails import PilotBatch as P; s=P.status();assert s["remaining_nano_usd"]>=P.maximum and all(t=="usage" for t,n,c in s["by_state_count_nano_usd"])'
 if [[ $reuse == 0 ]]; then mkdir "$d"; fi
'''+s[b:]
s=s.replace(' mkdir "$d/audit"', ' n=stratus48-$id\n export KUBECONFIG=$d/config\n if [[ $reuse == 0 ]]; then\n mkdir "$d/audit"').replace(' test "$(kubectl config current-context)"',' fi\n test "$(kubectl config current-context)"')
s=s.replace(' xargs -P4 -n1 docker exec "$n-control-plane" crictl pull < "$P/images.txt" > "$d/pull.log" 2>&1',''' export n
 xargs -P4 -n1 bash -c 'for delay in 0 5 15 30; do sleep "$delay"; if docker exec "$n-control-plane" crictl pull "$1"; then exit 0; fi; done; exit 1' _ < "$P/images.txt" >> "$d/pull.log" 2>&1''')
s=s.replace('case "$1" in','sha256sum -c --quiet "$Q/provision.sha256"\ncase "$1" in')
Path(__file__).with_name('provision.sh').write_text(s)
