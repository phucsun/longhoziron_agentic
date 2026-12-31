cd /home/tasdus_117/projects/longhoziron_agentic; K=research/round_04/codex_recovery/async56/codex
for x in a b; do timeout 1500 codex exec --sandbox read-only --ephemeral - < $K/prompt2$x.txt > $K/turn2$x.md 2>/tmp/claude-1000/s/042631122887/scratchpad/cx2$x.err & done; wait; wc -c $K/turn2?.md
