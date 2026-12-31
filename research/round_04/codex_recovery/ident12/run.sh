#!/bin/bash
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c lock.sha
(cd ../validation16; shasum -a 256 -c frozen.sha)
python3 -B bench.py > dev.jsonl
python3 -B report.py dev.jsonl > dev.txt
python3 -B test.py > tests.txt
python3 -B trial.py > new.jsonl
python3 -B report.py new.jsonl > new.txt
python3 -B checks.py > checks.txt
python3 -B test_witness.py
python3 -B history.py > history.txt
shasum -a 256 -c results.sha
