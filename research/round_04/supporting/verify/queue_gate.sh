#!/bin/bash
# E2 và Q: chạy ngay sau plan2. DEV: chỉ sau DEV-2 hợp lệ
cd "$(dirname "$0")" || exit 1
until [ -s plan2P.json ] && [ -s plan2G.json ]; do sleep 20; done
python3 -W ignore gate_real.py E2 > gate_E2.txt 2>&1; python3 gate_real.py Q > gate_Q.txt 2>&1; tail -2 gate_E2.txt; cat gate_Q.txt
until [ -s dev2_an.txt ] && [ ! -d .dev2_lock ]; do sleep 300; done
grep -q '^HỢP LỆ' dev2_an.txt || { echo 'DEV-2 không hợp lệ'; exit 1; }
python3 gate_real.py DEV > gate_DEV.txt 2>&1; rc=$?; cat gate_DEV.txt; exit $rc
