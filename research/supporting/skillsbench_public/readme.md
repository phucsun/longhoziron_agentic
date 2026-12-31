# Experiment Final Selected

This directory indexes the `experiment final selected` PR data for SkillsBench v1.1.

The trajectory files themselves stay in the leaderboard submission layout under
`submissions/skillsbench/v1.1/`. This directory only contains review and indexing
artifacts so maintainers can audit exactly what was merged.

## Files

- `selected_runs.jsonl`: one record per selected non-timeout trial.
- `coverage_by_task_model_mode.csv`: 88 task x model x skill-mode coverage view.
- `remote_tree_validation.json`: validation that PR6 contains every canonical file listed in the manifest.
- `failure_audit_summary.md`: human-readable summary of subagent failure-mode review.
- `failure_audit_aggregate.json`: machine-readable subagent review rows.

## Canonical per-trial files

Every selected run is expected to have:

- `config.json`
- `result.json`
- `timing.json`
- `trajectory/acp_trajectory.jsonl`
- `trajectory/llm_trajectory.jsonl`

Timeout trials are excluded from the 1150 selected non-timeout set. The failure-mode
audit flags are included for transparency; they do not move files out of the original
selection tree.
