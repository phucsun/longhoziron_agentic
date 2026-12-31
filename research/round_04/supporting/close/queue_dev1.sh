#!/bin/bash
# DEV-1 chạy SAU AX-1 và toàn bộ hàng đợi. Mỗi nhánh làm tiếp được.
cd "$(dirname "$0")" || exit 1
mkdir .dev_lock 2>/dev/null || { echo 'Đã có một DEV-1'; exit 1; }; trap 'rmdir .dev_lock' EXIT
busy(){ [ -d ../stopping/.st_lock ] || [ -d ../actions/.ax_lock ] && return 0; pgrep -f 'queue_st\.sh|queue_ax\.sh|queue_x\.sh|queue_p4\.sh|replay\.py|ax1\.py|e2\.py|p4_setreader|micro\.py|p7_long|p8_closed|sens\.py|p9\.py|cfgx|recov' >/dev/null; r=$?; [ $r != 1 ]; }
while :; do if busy; then sleep 180; else sleep 400; busy || break; fi; done
D=../parser_pilot/data/musique16k_diag.json
for a in B1F T5 T5-check T5-ans T5-link; do caffeinate -i python3 ../actions/loop.py $a $D dev1_$a.jsonl > dev1_$a.log 2>&1 || { echo "HỎNG $a"; tail -3 dev1_$a.log; exit 1; }; done
python3 an_dev1.py > dev1_an.txt 2>&1; rc=$?; cat dev1_an.txt; exit $rc
