#!/bin/bash
# chờ E2 xong đủ câu rồi chạy phép xác nhận (phụ lục CRITERIA) đúng một lần, CPU
set -o pipefail; cd "$(dirname "$0")" || exit 1; P=../parser_pilot
[ -e obs_140_256.json ] && { echo "đã mở tập xác nhận, không chạy lại"; exit 1; }
while kill -0 "$(cat $P/e2.pid)" 2>/dev/null; do sleep 30; done
python3 - <<'PY' || exit 1
import json,sys
I=[json.loads(l)['id'] for l in open('../parser_pilot/e2.jsonl')]
sys.exit(0 if len(I)==256==len(set(I)) else f'E2 thiếu hoặc trùng câu ({len(I)}, {len(set(I))}) => không phán quyết')
PY
python3 -W ignore obs_e2.py 140 256 | tee obs_140_256.txt && python3 carry2.py obs_140_256.json obs_0_140.json | tee carry2_140_256.txt || { echo "HỎNG => không phán quyết"; exit 1; }
