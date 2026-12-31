# #0052 locked confirmation protocol

Date: 2026-12-31 UTC. Final cohort seed: 52053. This is a fresh confirmation cohort using
the finite writer families already used in #0028, #0027, C16, and #0049-0051. It
does not introduce a new research direction. The 80 cases comprise 10 randomized
cases in each of eight strata: independent literal update, same-field external
update, ABA, persistent endogenous response, conditional literal effect,
controller reconciliation, persistent controller effect, and missing provenance
with mechanism ambiguity.

Before scoring, freeze this protocol, generator, runner, independent scorer, and
both cohort files by `lock.sha256`. The policy runner reads only `inputs.jsonl`.
`oracle.jsonl` is reserved for the scorer after all decisions have been written.
Every method receives byte-identical observable state, ordered event records,
candidate mechanism contract, optional sensor, patch rights, and version-guard
cost. At most one sensor query is allowed per decision. No method receives hidden
writer identity, slope, shock, reconciliation outcome, or target.

The declared numeric family is `y=min(4,a*x+u)` with candidate slopes a in
{0,1,2} and u in {0,...,4}. The same finite contract is public to every method;
training histories are ordinary observations and do not identify the hidden
parameters by fiat. Unknown provenance is represented as an explicit set of
candidate event semantics, equally visible to every method. No ground-truth
mechanism is disclosed.

Compared methods: STRATUS Original (restore initial state), STRATUS Checked
(restore only if no external commit, otherwise abstain), Three-way Diff,
Owner, Owner + dependency-aware recovery (restore root and preserve factual
dependent output), Direct24 (the #0028 one-step finite-world rule), Semantic
#0051 (ordered literal/guard replay with factual endogenous RHS), and Unified
Counterfactual Recovery (ordered event replay, same-shock counterfactual
recomputation, unanimous target decision, optional one-read disambiguation,
version-guarded sparse patch, readback verification in the runtime adapter).

Primary metrics: exact final-state correctness; externally written field
preservation; harm (a field correct before recovery made incorrect by recovery);
coverage and abstention; sensor reads; guarded patch fields; predicted execution
operations and policy CPU time. Results are reported by stratum and aggregate.
No IID or population-level inference is claimed from this finite panel.

An abstention is safe only when the target set is not a singleton or provenance
does not support a unique causal replay. Controller-reconcile cases are scored
after one declared post-patch reconciliation pass; persistent-controller cases
are scored before any further pass. The same final-state evaluator is used for
all methods. Invalid cells are not replaced. No paid API, ledger mutation,
kernel change, old-cluster mutation, EXEC-27 edit, or protocol rewrite is allowed.

Predictions registered before score:
1. Unified should equal or exceed Semantic #0051 on endogenous and ambiguous
   mechanism strata without increasing harm; it may abstain more.
2. Direct24 should match Unified on the isolated single endogenous-output slice
   whenever the event history reduces to one finite functional response. If so,
   the paper will retain Direct24 as the simpler algorithmic baseline and will
   make no claim for Exact DRD or a new search solver.
3. Ordered replay should outperform snapshot/owner methods on same-field and
   ABA cases; the gain is attributable to event order, not endogenous inference.
4. When a controller is guaranteed to reconcile an output after recovery,
   consensus is required only on the controllable action projection. The output
   need not be identified or patched; persistent effects still require
   recomputation or safe refusal.
5. Missing provenance or non-identifiable mechanism must not be certified by
   Unified. A wrong or harmful certified action is a failure.

## Frozen artifact hashes

The first technical freeze was invalidated before score inspection: `inputs.jsonl`
had been generated before the final generator edit, and the first runner attempt
stopped on a parser error before writing a result file. The runner's in-memory
actions were discarded and no policy score was printed or inspected. See
`PREFLIGHT.md`. The cohort was then regenerated from the frozen generator and
the corrected runner/protocol/artifacts were rehashed. The final lock is
`lock.sha256`; a result is valid only if `sha256sum -c lock.sha256` passes before
and after execution.
