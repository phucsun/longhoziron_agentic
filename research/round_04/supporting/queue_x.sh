#!/bin/bash
# chờ P9 xong rồi chạy X2 (recov), sau đó X1 (cfgx). Test hoặc bước chạy hỏng thì KHÔNG phân tích bước đó; X1 độc lập với X2 nên vẫn chạy.
set -o pipefail; cd "$(dirname "$0")" || exit 1
until [ -s p9/p9.json ] && [ -s p9/p9.log ] && ! lsof -t p9/p9.log >/dev/null 2>&1; do sleep 60; done
mf(){ (cd runtime_manifests && python3 make_manifest.py >/dev/null) || echo "manifest lỗi"; }
mf
(cd recov && python3 -W ignore test_recov.py && caffeinate -i python3 -W ignore recov.py run > run.log 2>&1 && python3 -W ignore recov.py an | tee an.txt) || { echo "X2 HỎNG"; tail -5 recov/run.log; }
(cd cfgx && python3 -W ignore test_cfgx.py && caffeinate -i python3 -W ignore cfgx.py A > a.log 2>&1 && caffeinate -i python3 -W ignore cfgx.py B > b.log 2>&1 && python3 -W ignore cfgx.py an | tee an.txt) || { echo "X1 HỎNG"; tail -5 cfgx/a.log cfgx/b.log; }
mf
