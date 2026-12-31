#!/bin/bash
# DEV-2: chỉ chạy sau DEV-1 và mọi phép đã xếp trước
cd "$(dirname "$0")" || exit 1
mkdir .dev2_lock 2>/dev/null || { echo 'Đã có một DEV-2'; exit 1; }; trap 'rmdir .dev2_lock' EXIT
until [ -s ../close/dev1_an.txt ] && [ ! -d ../close/.dev_lock ]; do sleep 180; done
D=../parser_pilot/data/musique16k_diag.json
grep -q '^HỢP LỆ' ../close/dev1_an.txt || { echo 'DEV-1 không hợp lệ: không tự chạy DEV-2'; exit 1; }
for a in T5-src T5-ent T5-last T5-orac; do caffeinate -i python3 ../actions/loop.py $a $D dev2_$a.jsonl > dev2_$a.log 2>&1 || { echo "HỎNG $a"; tail -3 dev2_$a.log; exit 1; }; done
python3 an_dev2.py > dev2_an.txt 2>&1; rc=$?; cat dev2_an.txt; exit $rc
