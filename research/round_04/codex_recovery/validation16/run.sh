#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c frozen.sha
shasum -a 256 -c stress.sha
P="${PYTHON_STATS:-$HOME/anaconda3/bin/python3}"
python3 -B data.py > panel.jsonl
"$P" -B stats.py > stats.txt
"$P" -B confirm_stats.py > rates.txt
python3 -B matched.py > matched.txt
python3 -B stress.py > stress.jsonl
python3 -B stress_table.py > stress.txt
python3 -B reserve.py > reserve.txt
python3 -B factors.py > factors.txt
python3 -B wait.py > wait.txt
python3 -B strict.py > strict.jsonl
