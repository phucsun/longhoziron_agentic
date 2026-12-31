# Cost study after ablation · exploratory
Use #0018 as development timing envelopes only. Compare the same selective
actions with projected followers left to converge vs recreated, plus empirical
constrained choice at 30 and 115 seconds. Two fresh multi blocks 304 and 305.
A control omits the faulty write. Common 120 s observation ceiling, score
deadline correctness separately (strict verified end by D, not request time).
This is an offline choice of a plan at dispatch, not a hard execution timer.
Freeze nominal costs for one restart 5, one reload 1, one second unavailable
per consumer 1, and one targeted read 0.1. Use observed worst completion
by class (all/temporal for the no-wait proxy, proposed/readall for wait)
and per-restart mean downtime. No fitted probability, confidence or SLA.
Prefer lower cost among plans feasible under all recorded times. If none,
decline. Use direct rules for ambiguous latched values, two probes max.
Hold queries fixed to isolate the convergence choice. Falsified if profiles
choose a missed deadline when the other matched branch meets it, or if they
do not reduce disruption given slack. No result-dependent retuning.
