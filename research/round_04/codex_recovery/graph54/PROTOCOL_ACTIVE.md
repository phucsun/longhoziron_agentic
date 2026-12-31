# #0054 refinement protocol (written after the first confirmation, before drawing c54r-*)

Development seeds: dev4-1..6. Confirmation: `c54r-0..7`, 100 cases per condition and seed. Locked: `lock_active.sha256`.
`runs` = isolated executions of one deterministic mechanism. Rerun baselines: `rerun` (selective re-execution), `rerun_memo` (also
reuses any input already in the log). All policies commit only what they can derive; nondeterministic writes cannot be rerun.

R1 active_b1 makes 0 wrong commits under none, branch, stale, *_det. (hidden: no guarantee.)
R2 With deterministic, fully attributed logs (none_det, branch_det, long_det, fan_det) active_b0, active_b1, rerun, rerun_memo are complete.
R3 There, runs: active_b0 < active_b1 <= rerun_memo < rerun, pooled per condition.
R4 The saving of active_b1 over rerun_memo is small (< 20% of runs) on branch_det and fan_det: tolerance to one undetected violation
   leaves almost nothing to save beyond memoised re-execution. A larger saving falsifies our reading of T5.
R5 With nondeterministic mechanisms (none, branch, stale) active_b1 commits more coordinates than rerun_memo.
