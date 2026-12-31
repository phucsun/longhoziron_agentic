#!/bin/bash
# ST-1 chạy SAU toàn bộ hàng đợi đang có; không đổi thứ tự hay giao thức của phép nào.
cd "$(dirname "$0")" || exit 1
mkdir .st_lock 2>/dev/null || { echo 'Đã có một ST-1 đang chờ hoặc chạy'; exit 1; }; trap 'rmdir .st_lock' EXIT
busy(){ pgrep -f 'queue_x\.sh|queue_p4\.sh|e2\.py|p4_setreader|micro\.py|p7_long|p8_closed|sens\.py|p9\.py|cfgx|recov' >/dev/null; r=$?; [ $r != 1 ]; }   # chỉ mã 1 (không thấy) mới là rảnh; lỗi pgrep coi như bận
while :; do if busy; then sleep 120; else sleep 300; busy || break; fi; done
[ -s ../cfgx/an.txt ] || { echo 'X1 chưa có phân tích hoàn tất (cfgx/an.txt): không tự chạy ST-1, cần xem lại hàng đợi'; exit 1; }   # an.txt chỉ được tạo khi cả hai phần X1 chạy xong
rc=0
for a in E J P; do caffeinate -i python3 replay.py $a > st_$a.log 2>&1 || { echo "HỎNG lượt $a"; tail -3 st_$a.log; rc=1; break; }; done
[ $rc = 0 ] && { python3 an_st.py > st_an.txt 2>&1 || rc=1; cat st_an.txt; }
exit $rc
