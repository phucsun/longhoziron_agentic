python3 run.py dev.json dev3.jsonl dev_run.jsonl && python3 an.py dev_run.jsonl
while [ "$(wc -l < test_x.jsonl)" -lt 100 ]; do sleep 10; pgrep -f 'ext_all.py' >/dev/null || break; done
[ "$(wc -l < test_x.jsonl)" -eq 100 ] || { echo "THIEU TRICH"; exit 1; }
python3 run.py test.json test_x.jsonl test_run.jsonl > run.log 2>&1 && python3 an.py test_run.jsonl | tee result100.txt
