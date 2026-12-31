#!/bin/bash
# chờ E2 xong đủ câu rồi chạy phép xác nhận đúng một lần (CPU)
cd "$(dirname "$0")" || exit 1; P=../parser_pilot
while kill -0 "$(cat $P/e2.pid)" 2>/dev/null; do sleep 30; done
[ "$(grep -c . $P/e2.jsonl)" -eq 256 ] || { echo "E2 không đủ 256: $(grep -c . $P/e2.jsonl) => không phán quyết"; exit 1; }
python3 -W ignore obs_e2.py 140 256 | tee obs_140_256.txt && python3 carry.py obs_140_256.json obs_0_140.json | tee carry_140_256.txt
