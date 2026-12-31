#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c lock.sha
shasum -a 256 -c confirm.sha
python3 -B paired.py > paired.jsonl
python3 -B table.py > paired.txt
python3 -B acquire.py > evidence.jsonl
python3 -B totals.py > scores.txt
python3 -B verify.py > verify.txt
python3 -B graph.py > graph.txt
python3 -B delayed.py > delayed.txt
python3 -B guard.py > guard.txt
python3 -B robust.py > robust.jsonl
python3 -B holdout.py > holdout.jsonl
python3 -B report.py > holdout.txt
python3 -B ablate.py > extra.jsonl
sed s/holdout.jsonl/extra.jsonl/ report.py | python3 -B > extra.txt
"$HOME/anaconda3/bin/python3" -I -B adapter.py > local.jsonl
