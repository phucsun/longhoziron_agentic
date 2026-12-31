#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B experiment.py > refined.jsonl
python3 -B analyze.py > refined.txt
python3 -B check.py > checks.txt
python3 -B stress.py > stress.jsonl
python3 -B tab.py > stress.txt
"$HOME/anaconda3/bin/python3" -I -B component.py > local.jsonl
test "$(wc -l < local.jsonl)" -eq 32
test "$(wc -l < refined.jsonl)" -eq 1208
test "$(wc -l < stress.jsonl)" -eq 4800
