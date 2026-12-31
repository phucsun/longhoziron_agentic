#!/bin/bash
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c lock.sha
(cd ../ident12; shasum -a 256 -c results.sha)
python3 -B audit.py > audit.txt
python3 -B revisit.py > legacy.txt
python3 -B eval13.py > dev.jsonl
python3 -B table.py dev.jsonl > dev.txt
python3 -B fresh.py > fresh.jsonl
python3 -B table.py fresh.jsonl > fresh.txt
python3 -B root.py > roots.jsonl
python3 -B metrics.py > metrics.txt
python3 -B relevance.py > relevance.jsonl
python3 -B verify.py > verify.txt
shasum -a 256 -c results.sha
