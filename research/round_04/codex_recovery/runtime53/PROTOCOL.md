# #0053 fresh-seed confirmation protocol (Track B, no LLM, no paid API)

**Question.** With identical evidence, contract, sensor and rights, does ordered twin replay with
Direct24 recomputation choose better recovery actions than simpler rules, and where does it not?

**Environment.** stratus51, Kubernetes v1.32.2. Every cell is a fresh Deployment in `lab53`; pods are held
by a scheduling gate, so the native deployment-controller and its status writes are real while no container runs.
Evidence is the kube-apiserver audit file (blocking mode, RequestResponse), read in place. No synthetic event.
The responder, reconciler, literal and unattributed writers are **controlled** clients with their own
ServiceAccounts; they are not Kubernetes-native controllers. Truth is a native twin in `twin53` that runs the same
external program without the agent write; the scorer also derives it analytically and requires both to agree.

**Seeds.** Development: 530010, 530020, 530021, 530022, `power*`. Confirmation: **5305301**, generated after the lock,
never inspected before. No case is replaced or dropped. Only environment exceptions (HTTP failure, timeout,
non-convergence; a closed list of exception types) are repeated, at most twice, and all are logged in `*.infra.log`.
The scorer refuses to compute statistics if any cell is missing or any integrity check fails.

**Size.** 60 cases in each of eight locked strata (agent_only, independent, same_field, aba, endogenous,
controller, missing_provenance, race) = 480; 24 in each of two secondary strata (predicate, composed) = 48.
528 cases x 10 methods = 5,280 cells. Power on development seeds at n=60, alpha .0125: >.99 against semantic51,
direct24_owner, three_way; .89 against owner.
The generator keeps the #0052 distributions of x0, delta, a, u and histories, without rejection sampling, so many
endogenous cases need no recomputation. Unattributed writers are literal in half of the cases (in #0052: never).

**Methods.** The eight of #0052: original (unmodified STRATUS snapshot apply), checked, three_way, owner,
owner_dependency, direct24, semantic51, unified. Two additions:
- `owner` and `owner_dependency` now implement last-writer ownership as in #0023/#0050. The #0052 runner restored
  the root even after a later external write. That variant is kept as `owner_legacy52`. `direct24` is kept as run in #0052.
- `direct24_owner` = correct ownership for the root, evaluated when the response happened, + Direct24 for the response.
  Strongest simple composition we know. It refuses unattributed writers.
All guarded methods use the same class, audit evidence, contract, sensor budget (1), UID/resourceVersion guard and
at most 5 plans. Mechanism slope and shock are never given; the family and two prior histories are public to all.

**Primary metric.** Exact final state (replicas, minReadySeconds, revisionHistoryLimit) after convergence, on the 480
locked cases, **and the method executed**. Abstention is never success, even if the untouched state happens to be right;
that count is reported separately (`state_correct_incl_abstain`). The #0052 scorer did count it. Four primary contrasts, unified vs semantic51, owner, direct24_owner,
three_way: exact two-sided sign test on paired cases, Holm over four, alpha .05. Stratified paired bootstrap 95% CI.
**Secondary.** Harm (a field right before recovery and wrong after), wrong commit (executed and not exact),
preservation of externally written fields, coverage, abstention, correctness when executed, sensor reads, replans,
latency, all by stratum; the subgroup whose response must change; the two secondary strata. Wilson intervals.

**Predictions that can fail.**
P1 unified > semantic51, from endogenous/race recomputation and from attribution consensus.
P2 unified > owner on endogenous and race; unified may be < owner on missing_provenance, where owner commits
without evidence. Its extra exact cases there must come with wrong commits.
P3 unified = direct24_owner in every locked stratum except missing_provenance. If so, no advantage over this simple
composition may be claimed for recomputation itself.
P4 unified has zero wrong commits. One wrong commit falsifies the soundness claim under the declared contract.
P5 unified > direct24_owner on predicate; equal on composed.

**Component ablation.** `ablate.py 5305302 1000`, run once after the lock: the same decision core and the same generator in the
offline transaction loop, 1,000 cases per stratum. The live panel tests the runtime; this gives the precision that the
live size cannot. Live/offline agreement is checked cell by cell with `power.py CASES PREFIX`. Descriptive, no tests.

**Scope.** Strata are fixed and equally weighted, so pooled rates describe this panel, not production frequencies.
Results are conditional on a correct mechanism family, bound input reads and a complete log.
No change to code, baselines or analysis after the lock; failures are reported as they are.
