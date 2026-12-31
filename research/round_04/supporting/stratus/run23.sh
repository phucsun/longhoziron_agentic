cd "/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus"
for i in 0 1 2 3 4 5 6 7; do python3 exec21.py e23 $i 8 1 > /private/tmp/claude-501/s/857008143190/scratchpad/p_$i.j 2>/private/tmp/claude-501/s/857008143190/scratchpad/p_$i.err & done; wait
for i in 0 1 2 3; do python3 exec19.py e23 $i 4 > /private/tmp/claude-501/s/857008143190/scratchpad/q_$i.j 2>/private/tmp/claude-501/s/857008143190/scratchpad/q_$i.err & done; wait
cat /private/tmp/claude-501/s/857008143190/scratchpad/p_?.j > ep23_c.jsonl; cat /private/tmp/claude-501/s/857008143190/scratchpad/q_?.j > ep19_e23.jsonl; cat /private/tmp/claude-501/s/857008143190/scratchpad/p_*.err /private/tmp/claude-501/s/857008143190/scratchpad/q_*.err | tail -4
python3 an20.py ep23_c.jsonl | tee an23.txt; python3 an23.py | tee -a an23.txt
