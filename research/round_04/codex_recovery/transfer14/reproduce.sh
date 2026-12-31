#!/bin/bash
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c lock.sha
shasum -a 256 -c results.sha
python3 -B check.py
python3 -B audit14.py
python3 -B diagnostic.py
python3 -B report.py
python3 -B budget.py
python3 -B workload.py | diff - workload.txt
out=$(mktemp -d)
python3 -B model.py holdout > "$out/replay.jsonl"
python3 -B - "$out/replay.jsonl" <<'PY'
import sys,json
def load(p):return [r[:10] for r in map(json.loads,open(p))]
assert load('held.jsonl')==load(sys.argv[1])
PY
"${PYTHON_STRATUS:-$HOME/anaconda3/bin/python3}" -I -B transport.py > "$out/bridge.jsonl"
diff bridge.jsonl "$out/bridge.jsonl"
echo "offline replay OK $out"
