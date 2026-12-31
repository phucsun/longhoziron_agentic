#!/bin/bash
# chờ E2 xong đủ câu rồi chạy phép xác nhận (phụ lục CRITERIA) đúng một lần, CPU
set -o pipefail; cd "$(dirname "$0")" || exit 1; P=../parser_pilot
[ -e obs_140_256.json ] && { echo "đã mở tập xác nhận, không chạy lại"; exit 1; }
while kill -0 "$(cat $P/e2.pid)" 2>/dev/null; do sleep 30; done
python3 - <<'PY' || exit 1
import json,sys
sys.path.insert(0,'.')
P='../parser_pilot/';I=[json.loads(l)['id'] for l in open(P+'e2.jsonl')]
a,b=([str(r['index']) for r in json.load(open(P+f'data/{s}_100.json'))] for s in('hqa','2wiki'));W=[x for p,q in zip(a,b) for x in('hqa-'+p,'2wiki-'+q)][:256]
sys.exit(0 if I==W and len(set(I))==256 else f'E2 thiếu, trùng, sai câu hoặc sai thứ tự ({len(I)}) => không phán quyết')
PY
python3 -W ignore obs_e2.py 140 256 | tee obs_140_256.txt && python3 -c "import json;f=lambda n:{x['id'] for x in json.load(open(n))['CH']};a,b=f('obs_140_256.json'),f('obs_0_140.json');assert len(a)==116 and len(b)==140 and not a&b,(len(a),len(b),len(a&b))" && python3 carry2.py obs_140_256.json obs_0_140.json | tee carry2_140_256.txt || { echo "HỎNG => không phán quyết"; exit 1; }
