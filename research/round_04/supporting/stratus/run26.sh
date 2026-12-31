#!/bin/bash
cd "$(dirname "$0")"; S=/private/tmp/claude-501/s/857008143190/scratchpad
for p in 0 1 2 3 4 5 6 7; do python3 exec24.py e26 $p 8 1 > $S/z_e26_$p.pkl 2> $S/z26_$p.err & done; wait
for p in 0 1 2 3 4 5 6 7; do python3 exec25.py e26 $p 8 1 > $S/w_e26_$p.pkl 2> $S/w26_$p.err & done; wait
cat $S/z26_?.err $S/w26_?.err | tail -5
python3 an26p.py $S/z_e26 $S/w_e26 ep26.jsonl > an26.txt; cat an26.txt
