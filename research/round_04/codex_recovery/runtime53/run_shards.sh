#!/bin/bash
# run_shards.sh CASES.json OUT.jsonl NSHARDS   (resumable: finished cells are skipped)
. ./env.sh; for i in $(seq 0 $(($3-1))); do $PY panel.py $1 $2 $i $3 > ${2%.jsonl}.$i.log 2>&1 & done; wait; tail -qn 1 ${2%.jsonl}.*.log | sort | uniq -c | sort -rn | head
