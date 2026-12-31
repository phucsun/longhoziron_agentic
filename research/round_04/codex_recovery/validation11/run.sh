#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
(cd ../validation16; shasum -a 256 -c frozen.sha)
shasum -a 256 -c lock.sha
python3 -B bench.py > trials.jsonl
"${PYTHON_STATS:-$HOME/anaconda3/bin/python3}" -B summary.py > summary.txt
python3 -B region.py > region.txt
python3 -B more.py > more.txt
python3 -B counter.py > counter.jsonl
python3 -B - <<'PY' > counter.txt
import json,collections
print(collections.Counter((x['mask'],x['change'],x['unsafe']) for x in map(json.loads,open('counter.jsonl'))))
PY
python3 -B contingent.py > contingent.txt
shasum -a 256 -c results.sha
