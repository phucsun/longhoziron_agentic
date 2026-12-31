#!/bin/bash
# AX-1 chạy SAU ST-1 và toàn bộ hàng đợi; không đổi phép nào đang có.
cd "$(dirname "$0")" || exit 1
mkdir .ax_lock 2>/dev/null || { echo 'Đã có một AX-1'; exit 1; }; trap 'rmdir .ax_lock' EXIT
busy(){ [ -d ../stopping/.st_lock ] && return 0; pgrep -f 'queue_st\.sh|queue_x\.sh|queue_p4\.sh|replay\.py|e2\.py|p4_setreader|micro\.py|p7_long|p8_closed|sens\.py|p9\.py|cfgx|recov|loop\.py' >/dev/null; r=$?; [ $r != 1 ]; }
while :; do if busy; then sleep 180; else sleep 300; busy || break; fi; done
[ -s ../stopping/st_an.txt ] || { echo 'ST-1 chưa có phân tích: không tự chạy AX-1, cần xem lại'; exit 1; }
caffeinate -i python3 ax1.py run > ax1.log 2>&1 || { tail -3 ax1.log; exit 1; }
python3 an_ax.py > ax1_an.txt 2>&1; rc=$?; cat ax1_an.txt; exit $rc
