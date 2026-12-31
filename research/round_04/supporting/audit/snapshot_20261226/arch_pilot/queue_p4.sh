# chờ nhánh B1 đủ 256 câu và tiến trình ghi nó kết thúc, rồi chạy P4 (câu 60-119, đã khoá)
cd "$(dirname "$0")"; S=../parser_pilot/e2s.jsonl
until [ -f $S ] && [ "$(grep -c . $S)" -ge 256 ] && ! lsof -t ../parser_pilot/e2s.log >/dev/null 2>&1; do sleep 60; done
caffeinate -i python3 p4_setreader.py > p4.log 2>&1; echo "mã $?"; tail -25 p4.log
