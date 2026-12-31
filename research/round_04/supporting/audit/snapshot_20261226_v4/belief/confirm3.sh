#!/bin/bash
# sau confirm2.sh: phán quyết C5–C7 đúng một lần trên câu 140–256
set -o pipefail; cd "$(dirname "$0")" || exit 1
[ -e filt_140_256.txt ] && { echo "đã chạy"; exit 1; }
while pgrep -f belief/confirm2.sh >/dev/null; do sleep 20; done
[ -s carry2_140_256.txt ] && grep -q 'PHÁN QUYẾT' carry2_140_256.txt || { echo "phép xác nhận trước hỏng => không phán quyết"; exit 1; }
python3 c58.py obs_140_256.json obs_0_140.json | tee c58_140_256.txt && python3 orc.py obs_140_256.json | tee orc_140_256.txt && python3 why.py obs_140_256.json obs_0_140.json | tee why_140_256.txt && python3 filt.py obs_140_256.json obs_0_140.json | tee filt_140_256.txt || { rm -f filt_140_256.txt; echo HỎNG; exit 1; }
