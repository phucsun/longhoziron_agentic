# 1. Working title
Counterfactual Recovery under Concurrent External Interventions and Mechanism Uncertainty

Working draft, updated 31 December 2026. **Confirmed** denotes a reproduced, pre-specified result on a finite synthetic panel only. **Preliminary** denotes exploratory analyses, including comparisons added after inspecting that panel. **Pending** denotes an untested claim. All artifact links below are relative to this draft.

> **Status after #0053: not submission-ready.** The method now runs inside STRATUS on real kube-apiserver audit evidence and was confirmed on a locked fresh seed. Its advantage over a simple composition (Owner + Direct24) is confined to writes with missing provenance, and a short rule written after seeing the results reproduces it on all eight locked strata. Misspecified mechanism families, native endogenous controllers, a second domain and autonomous LLM runs are **pending**. The #0052 table is superseded (Section 2.2). See [#0053](../../codex/0053_2026-12-31_unified_runtime_confirmation.md).

## 2. Abstract
When a long-horizon agent undoes a mistaken write, restoring a snapshot erases later external updates, and restoring only the fields the agent still owns keeps values that other writers computed from the mistake. We study recovery as a counterfactual question: what would the state be had the agent not written, with every external input unchanged? We replay the ordered write history on a twin without the agent's write, recompute declared responses at the state each writer would have seen, act only when all mechanisms consistent with the evidence agree on the action, and otherwise read one sensor or abstain. In a locked Kubernetes panel of 480 generated cases from eight mechanism strata, driven by real API-server audit logs, this rule recovered 465 exactly, abstained on 15 and committed no incorrect state. Last-writer ownership recovered 451 and committed 29 incorrect states; snapshot rollback committed 321. An ownership rule combined with the same finite-world test for the response matches our rule on every locked stratum with complete provenance, so we claim the recovery criterion and its conditions, not a new solver. Results assume a correct finite mechanism family and a complete log.

**Claim boundary.** All rates describe this generator and its equal stratum weights. Zero incorrect commits in 480 cases is not evidence of a zero rate. External responders and reconcilers are controlled clients; only the Deployment and ReplicaSet controllers are native. The C16 results later in this file are a separate simulation and are not pooled.

## 2.1 Final method and confirmation (#0053)

Let `W(D)` be the finite transition worlds consistent with the ordered log, two prior histories and a public contract. A world fixes the response parameters and, for an unattributed write, whether it was a literal or a response. Each world replays `s'_{j+1}=g_j^w(s'_j,u_j)` without the agent write and with the factual exogenous inputs. Let `π` drop coordinates that a declared controller will recompute. The method commits when `{π(s'_n(w))}` is a singleton. If not, it reads the sensor once when some answer could make it a singleton. Otherwise it abstains. The decision rule is Direct24 unchanged; the additions are ordered replay and treating writer identity as one of the unknowns. Patches test UID and resourceVersion, are replanned at most five times, and are read back before the rollback receipt is released.

The protocol, code, baselines and analysis were locked before the confirmation seed was generated. Success requires that the method executed and the final state is exact; abstention is never success. An incorrect commit is an executed recovery whose final state is not exact. Harm is a field that was right before recovery and wrong after it.

| Method (480 cases) | Success | Incorrect commit | Abstain | Harm | External fields kept / 420 |
|---|---:|---:|---:|---:|---:|
| STRATUS Original | 159 | 321 | 0 | 297 | 99 |
| STRATUS Checked | 64 | 0 | 416 | 0 | 375 |
| Three-way Diff | 391 | 89 | 0 | 60 | 331 |
| Owner | 451 | 29 | 0 | 0 | 391 |
| Owner + dependency-aware | 360 | 120 | 0 | 96 | 300 |
| Direct24 | 294 | 121 | 65 | 121 | 289 |
| Semantic (#0051) | 399 | 21 | 60 | 0 | 391 |
| Owner + Direct24 | 415 | 0 | 65 | 0 | 410 |
| **Ours** | **465** | **0** | 15 | **0** | **410** |

Against Owner the paired result is 19 wins and 5 losses (difference 0.029, 95% CI 0.010 to 0.048, exact sign test with Holm correction p = 0.0066). The wins come from endogenous responses (15/2) and races (4/1); under missing provenance Owner wins 2 and loses 0, while committing 8 incorrect states there. Against Owner + Direct24 the result is 50 wins and 0 losses, all under missing provenance.

**Exploratory: a simple rule suffices on these strata.** After seeing the results we added one rule to Owner + Direct24: for an unattributed write, test both readings, read the sensor if they disagree, and abstain if they still do. It matches our method on all eight locked strata. It differs only on a secondary stratum with conditional writes. We therefore attribute the gain to the criterion, not to general-purpose inference.

**Component analysis (descriptive).** We drew 1,000 cases per stratum from one generator and one seed. These are not 8,000 independent workloads and we report no tests. Removing write history costs correctness under ABA; removing recomputation yields 435 incorrect commits; removing the identifiability test yields 658. Modelling ambiguous attribution adds 783 successes and changes no incorrect commit: in all 783 the observed value is certified as already correct.

**System rehearsal.** The full STRATUS crew ran six episodes with scripted model responses and the native AIOpsLab evaluator. All six passed. In both concurrent episodes of the original system the external update was lost although the evaluator reported success; our method preserved it. With one run per cell, this is evidence about the pipeline and the evaluator, not about agent effectiveness.

## 2.2 Superseded #0052 numbers

The earlier 80-case table counted abstention as success when the untouched state was already right, and its Owner baseline overwrote later external writes. Corrected success / incorrect commit / abstain / harm: Original 26/54/0/51; Checked **0**/0/80/0 (reported 20 exact); Three-way 56/24/0/10; Owner **66**/14/0/**0** (reported 50 exact, harm 16); Owner + dependency-aware **52**/28/0/**25** (reported 36 exact, harm 41); Direct24 42/26/12/16; Semantic 68/2/10/0; Unified 77/0/3/0. The original table is kept in the [#0052 report](../../codex/0052_2026-12-31_unified_counterfactual_recovery.md), marked superseded.

**Sections 3–16 below preserve the earlier C16 formulation and evidence.** They
are not the current algorithm or the #0053 confirmation and must be reconciled
before submission; do not combine their denominators or claims with this section.

## 3. Introduction
An agent changes a desired state, controllers react, and an independent operator updates another field. Recovery must separate dependence, effect and necessity. Reading a changed field does not imply a changed output. Even an affected output may converge without intervention. Our question is whether one can identify a minimum-cost common recovery action without identifying all dynamics. We study this question on finite mechanisms before making any claim about real clusters.

## 4. Motivation and illustrative examples
A root should return from 3 to 1. An observed child output 3 is consistent both with copying the root and with returning a fixed external signal 3. The counterfactual targets are 1 and 3. If both writers reconcile in time, restoring only the root works for both. If either writer may stall, no static child value works across both stalled worlds. If only the copy writer can stall, writing 1 suffices, although that extra write is unnecessary in the responsive signal world. These examples separate sufficiency, necessity and per-world optimality.

## 5. Related work
[STRATUS, NeurIPS 2025](https://papers.neurips.cc/paper_files/paper/2025/file/47a6e9e2c3019f13ad94a0f259fe4970-Paper-Conference.pdf) motivates transaction rollback and retry under exclusive writing and faithful undo. We extend the setting to external changes. [RETRO](https://www.usenix.org/legacy/events/osdi10/tech/full_papers/Kim.pdf) motivates selective re-execution. [Partial counterfactual identification](https://proceedings.mlr.press/v162/zhang22ab.html) motivates retaining observationally compatible alternatives. [Decision region determination](https://proceedings.mlr.press/v33/javdani14.html) allows overlapping acceptable decisions. [EC²](https://arxiv.org/abs/1010.3091) motivates a greedy comparison that cuts edges between different targets. [Huang et al., 2026](https://arxiv.org/abs/2612.48887) retain the operations that fit each edit and undo an edit only when every replay agrees; this is the closest prior work and it already states our agreement criterion. Their alternatives are independent per edit and the true operation is assumed to be among them. [Han, Chen and Darwiche](https://arxiv.org/abs/2211.13447) bound the treewidth cost of counterfactual inference. [Bucket elimination](https://ics.uci.edu/~dechter/publications/r76A.pdf) provides the inference machinery for a separate small-width graph prototype. We claim neither invention of these principles nor transfer of their approximation guarantees. A comprehensive priority assessment is pending.

## 6. Problem formulation
Inputs are the intended root value, live vector v, an ordered writer graph, observed external signals, an archive index and a finite class of writer functions and delays. The agent may buy up to b archive answers. The simulator provides these inputs exactly, an optimistic assumption. Fix a deadline and a set H of worlds consistent with observations. Replay the exogenous inputs without the faulty root action to obtain T_h. Let F_h(p) denote execution after a static field patch p followed by the allowed controller updates. Loss is final Hamming distance to T_h. Controlled patches are unrestricted on modeled writable fields. In a deployment, authorization and intermediate safety must also constrain feasibility.

## 7. Proposed architecture
~~~mermaid
flowchart LR
 A[Action log and live observations] --> B[Joint feasible worlds]
 B --> C[Replay targets and response schedules]
 C --> D[Common action test]
 D -->|unresolved| E[Choose historical observation]
 E --> B
 D -->|certified| F[Conditional patch and independent validation]
 D -->|budget exhausted| G[Abstain or score partial repair separately]
~~~

| Module | Input | Representation and output |
|---|---|---|
| Joint propagation | Factual tuples, candidate functions, signals | Consistent world indices and target vectors sharing the same writer choices |
| Recovery action identification | Targets, live values and possible schedules | Mandatory values, a patch and a model-relative certificate |
| Evidence acquisition | Remaining worlds, indexed archive, budget | A query or stop decision, then a restricted set of worlds |
| Execution | Patch, UID, version and validation contract | Conditional local patch or refusal, awaiting independent validation |

The frozen implementation enumerates independent writer assignments and preserves each assignment along its path. The graph prototype can express shared unknowns. It is not part of the frozen result. The original diagnosis, mitigation, prompts and retry loop are intended to remain unchanged. Only a local rollback component has been exercised.

## 8. Mathematical formulation
For a nonempty H define P_h = {p : F_h(p) = T_h}, including applicable safety constraints. A sufficient common action exists iff P = ∩ₕ P_h is nonempty. A minimum-cost common plan minimizes c(p) over P. In a finite domain with finite costs a nonempty P guarantees attainment. In a continuous domain compactness and lower semicontinuity suffice. A simultaneously optimal action requires ∩ₕ argmin over P_h of c(p) to be nonempty. This is stronger. A field is necessary in world h if every sufficient plan must write it. Equality of necessary supports across worlds need not identify the values to write.

For each node j define W_j as the values T_h(j) in worlds where j does not reconcile by the deadline. Include the root as persistent. In the ordered overwrite model, a static common patch exists iff every W_j has at most one value. Patch singleton requirements differing from live. Leave empty requirements alone. Reject inconsistent evidence instead of treating an empty H as a universal certificate.

Under arbitrary current delays including simultaneous stalling for each mechanism, W_j equals the marginal target set. Then the common-action test reduces to target-vector identification. The frozen robust solver cannot demonstrate action identification with ambiguous targets in that regime. The broader theory applies when there is trustworthy information about response.

## 9. Algorithm and pseudocode
An archive record gives a writer index, old and new input, external signal and time. The acquired answer is one output. Delay affects which input the historical writer used. The future schedule can differ. On the frozen robust path, let L(H) be zero for a unique target and |H| otherwise. For remaining budget b, define V(H,0)=L(H) and V(H,b)=min(L(H), min_q Σ_y V(H_qy,b−1)). This minimizes unresolved world mass under uniform weights on the enumerated assignments. It does not optimize realized recovery rate, distinct semantic models or write cost. Redundant syntactic assignments can distort the prior.

~~~text
Filter candidates by factual evidence
Replay each feasible assignment with the intended root
While evidence budget remains
    Partition assignments by each possible archive answer
    Evaluate the finite-horizon decision loss
    Stop if no strict improvement is possible
    Read the selected answer and restrict assignments
    Reject an unsupported answer
Collect required values for each field
Return patch and conditional certificate
Only submit a certified patch in strict mode
~~~

Unsupported answers are handled by the new validation wrapper. The frozen implementation alone can raise a missing-key error. With n nodes, M feasible assignments and Q records, replay and response preprocessing cost O(M(n+Q)). A conservative bound for memoized planning is O(S M (n+Q)) for S distinct belief-budget states, exponential in the worst case. The path projection with known schedules and independent writers uses O(Σ_j |H_j||V_prev|) local evaluations. The factor prototype projects one marginal at a time using existential elimination. Complexity depends exponentially on induced width, not solely on node count. A repeated query planner over this prototype remains pending.

### Action regions under an explicit write budget
For a direct intervention budget w, form R_p = {h in H such that F_h(p) = T_h and c(p) ≤ w}. A terminal belief I is accepted if it is contained in some R_p. Compute admissibility before selecting observations. In the full-stall regime each world has one canonical minimal patch, the difference from live. If its cost exceeds w, that world has no successful static action. Otherwise the canonical patch determines its region. With the same live vector, two distinct targets cannot be attained by the same unconditional patch when every writer can stall. Grouping worlds by canonical action is therefore equivalent to grouping by target when all targets are affordable.

## 10. Theoretical analysis
**Ordered overwrite characterization.** A stalled field retains its patch value or the live value, so incompatible demands make a static solution impossible. Conversely, patching each distinct required mismatch and letting responsive nodes update in topological order gives the target by induction. Every such mismatch must be changed in at least one world. With positive additive write costs, no cheaper common plan exists. Assumptions include complete modeled parents, fixed exogenous signals, no unmodeled writes, full overwrites, a valid topological sweep, and no coupled safety constraints.

**Evidence necessity.** If P is empty and exact recovery is required, observations, waiting with new information or an expanded action interface are necessary. A budget-b certificate exists for every possible answer iff there is a query tree of depth at most b with nonempty common-plan intersections at every reachable leaf. This follows by induction on the first query. If observationally inseparable worlds have empty joint intersection, no such tree exists. Pairwise overlap alone is insufficient for arbitrary action sets.

**C15 and C16.** For independent deterministic chains with known convergence flags, feasible local domains forming a Cartesian product and candidate patches restricted to unanimous target values, split the chain at persistent nodes. A responsive node overwrites any direct patch. Correcting an identifiable persistent head fixes its entire responsive segment without affecting other segments. Omitting it makes at least that head wrong in every world. Consequently these corrections satisfy the C15 per-world error-set constraint and minimize its lexicographic worst loss, aggregate loss and write count. Segment independence extends to forests without remerging under the same costs. It can fail with correlated domains or a responsive merge fed by an unresolved parent. Finite replay agreement is not the proof.

**Correlation.** If B=C=h, projecting independent value sets before computing B XOR C introduces an impossible outcome. Our reference implementation represents repeated parameters as one variable shared across factors. Join all factors mentioning an eliminated variable, then project it away. This preserves the set of extendible assignments by existential quantification. Singleton target projections suffice for the fully stalled robust test. Arbitrary joint constraints on permissible patches require keeping the corresponding action variables and constraints. We do not claim an efficient solver for general cyclic, stateful, or high-width systems.

**Contingent recovery.** For any first intervention and observation, the remaining budget must permit a common continuation within each reachable posterior for guaranteed success. An uninformative silent branch compatible with all disagreeing targets and total future stalling rules out that guarantee. A reliable signal separating those same worlds can make a conditional policy feasible. For example, when the disputed child must be set to 1 or 3 and a trusted observation reveals which writer is present before the deadline, one conditional write suffices. Merely waiting for a signal that may never arrive does not provide this guarantee.

**Decision-relevant deviations.** Under the ordered overwrite contract, a patch is sufficient under a family of deviations exactly when every persistent node retains its deviated target in every compatible world. Necessity follows from persistence. Sufficiency follows by replaying responsive nodes in order. A wrong prediction for a responsive intermediate is harmless if downstream persistent demands are invariant. With no trusted response, a change in any required target value can break the certificate. Two observationally indistinguishable tables can agree on all acquired records and assign different values to a single unvisited replay input. No verifier observing only those records can distinguish them.

## 11. Experimental protocol
The [frozen archive](codex_recovery/validation16/frozen.tgz) preserves the previous algorithms and protocols. The [replication protocol](codex_recovery/c16_decision/confirm.md) specified 480 fresh simulated seeds, eight functions, one or two edges, delays 1, 2 or beyond the horizon and six indexed observations. Each method could use two answers. Two paired executions share evidence, one under stable timing and one with all controllers delayed. The pre-specified primary endpoint counts certified-but-wrong episodes after delay shift versus the timing-dependent predecessor. The entropy comparison, new budget controls, mechanism clusters and stress tests are exploratory. There is no independent real-world test here.

A mechanism cluster is the ordered writer-function tuple (71 groups), with a sensitivity analysis including delays (217 groups). Percentile intervals resample paired clusters 20,000 times preserving episode weighting. Tests flip the sign of each cluster difference exactly under sign exchangeability. Episode-level two-sided exact McNemar tests are supplementary. P-values are nominal and unadjusted. These assumptions do not imply deployment-level sampling. Intermediate damage is measured immediately after the direct patch and before reconciliation. Total writes include changed fields during reconciliation. Exact recovery concerns all modeled fields, not workload success.

## 12. Current experimental results

**Confirmed within the locked simulator protocol.** The primary count fell from 91/480 to 0/480. Among certified cases the denominators were 441 and 438 respectively. The cluster-bootstrap interval for the reduction per episode was 9.47–28.89 percentage points (analysis added after freezing). Zero observed failures is not a universal guarantee.

**Preliminary comparisons.** Each row uses 480 episodes. Partial actions are permitted in this table.

| Method | Reads | Direct writes | Certified | Exact stable | Exact delayed | Intermediate errors | Final errors stable / delayed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Root and wait |0|480|not evaluated|436|333|174|53 / 174|
| Timing-dependent predecessor |348|531|441|474|370|123|7 / 123|
| Same queries with delay guard |348|594|373|474|426|60|7 / 60|
| Entropy with guard |688|611|411|465|449|43|19 / 43|
| C16 Robust |413|631|438|472|462|23|10 / 23|
| EC² over targets with guard, two reads |960|625|427|470|460|29|13 / 29|

Robust minus protected entropy gives 7/473/0 wins/ties/losses under stable timing and 13/467/0 under delay. Differences are 1.46 and 2.71 percentage points, cluster intervals [0.52,2.71] and [1.30,4.44], cluster p=0.015625 and 0.000977. All 13 delayed wins used extra direct writes. At exactly two reads each, EC² trails by two delayed episodes (cluster p=0.5). This is insufficient evidence of superiority over EC².

**Strict execution simulation.** When an uncertified patch is withheld, the wrong root remains. Robust succeeds on 438/480 with 42 refusals, entropy on 411/480 with 69 refusals under both schedules. Both are exact on the same 411 jointly certified cases with identical aggregate writes (533). The local adapter still requires external validation.

### New pre-specified simulation comparison
[Protocol and code](codex_recovery/validation11/protocol.md) were hashed locally before generation. We sampled 960 new seeds from the same finite family and tested caps of 0–2 reads and 1–3 direct changes per episode. All compared policies could stop at certification or when no observation branch could reach an affordable certificate. The latter is a model-based feasibility search, with computational cost beyond the number of observed labels. The committed primary comparison used strict execution, two reads and three changes. Strict refusal leaves an incorrect root in these fixtures, so coverage and exact success coincide by design.

| Policy | Strict exact / 960 | Reads | Direct changes, strict | Partial exact stable / stalled | Partial errors before / after stable sweep |
|---|---:|---:|---:|---:|---:|
| Protected model entropy |823|738|1054|929 / 888|92 / 37|
| Early-stop EC² |851|685|1093|935 / 899|79 / 29|
| Disjoint action-region HEC |851|685|1093|935 / 899|79 / 29|
| Greedy one-step certification |860|647|1105|937 / 903|79 / 27|
| Frozen C16 Robust |872|830|1132|942 / 912|61 / 20|
| Exact decision-region search, secondary |872|669|1132|not scored|not scored|

**Confirmed within the new simulation protocol.** The strict difference versus EC² was 21 wins, 939 ties, zero losses, or 2.19 percentage points (95% paired cluster interval 1.31–3.33, exact cluster sign-flip p=0.00000763, 72 ordered mechanism clusters). Strict residual errors immediately after the decision and after reconciliation were 168 and 168 for C16 versus 207 and 207 for EC². No false certifications occurred in the correctly specified test. A common cap does not equalize realized spending. EC² without the reachability stop used 710 reads for the same 851 successes. Latency proxies count sequential reads plus a patch phase on accepted episodes, 1.77 for C16 versus 1.59 for EC². No wall-clock cluster latency is implied.

**Preliminary budget sensitivity.** At write caps 1, 2 and 3 with two reads, C16 certified 637, 846 and 872. EC² certified 629, 831 and 851. Greedy certified 628, 842 and 860. The independent region solver used bit sets for action membership and evaluated each possible first observation followed by the best conditional second observation, minimizing expected reads among equal-coverage choices. It exactly matched C16 acceptance on all 960 episodes at every write cap, with 539, 655 and 669 reads compared with 736, 820 and 830. The frozen policy spends more reads in part because its dynamic program takes the first maximizing test. See [cost grid](codex_recovery/validation11/pareto.csv) and [independent region results](codex_recovery/validation11/region.txt). The region solver was evaluated separately after the primary comparison.

## 13. Ablation studies
Under a cap of two direct field changes per episode, keeping the root and earliest remaining change, delayed exact counts are 445 for Robust, 437 for entropy and 445 for EC². Truncation invalidates the original certificate. Under exactly 611 aggregate writes with 480 mandatory roots, uniformly subsampling optional writes gives expected delayed successes 442.95 versus 449 for entropy. Allocating complete smallest bundles first gives 452 versus 449, and EC² reaches 453. The sign depends on allocation. These calculations are offline budget diagnostics, not recommended deployment policies.

On the earlier 600-case panel C13 plus wait and C16 both achieved 489 exact recoveries with 897 total changes. C16 used 693 direct writes against 702. On the new 480 cases, applying the same robust identified values after waiting yields 471 stable successes with 522 direct writes, versus 472 with 631 upfront. Policies receive one sweep at the same deadline. No second sweep is granted in that sensitivity test.

## 14. Failure analysis
**Preliminary, paired stress fixtures.** Each condition uses 240 simulated episodes. False certificates depend on the omitted mechanism. Among 204 certificates under an omitted branch, 110 were wrong. With a wrong parent, 49/206 were wrong. Hidden memory led to 23/199 and an unseen arithmetic rule to 212/215. One additional reserved record identified only some contradictions. The test can reject incompatible evidence, but cannot certify that a hypothesis class is complete. When an unobserved equality restricts writer functions, ignoring it can be conservative. Enforcing the true equality diagnostically increased certifications from 202 to 217, without granting that equality to the frozen algorithm.

**Localized falsification and timing.** In 409 certified two-edge cases, the analyst allowed an arbitrary change to one first-writer table entry while preserving recorded answers. In 393 cases an alternative first target remained possible. With a responsive first writer and a persistent second writer, the alternatives invalidated the original plan in at least one compatible world in 202 cases. In the other 191 the downstream writer masked every such deviation. With a persistent first writer all 393 admitted counterexamples. With two responsive writers none did, under the stated ordered sweep. These are conditional sensitivity tests, not frequency estimates or known response types in deployment. In a separate diagnostic permitting a root write before certification, observing the first child after one tick identified the target in 10 of 88 previously unresolved stable episodes. No episode had a guaranteed resolution across all response branches. This observation has extra cost and is outside strict evaluation.

### Local evidence under structural misspecification

A follow-up study starts **after** authorized root repair. Its downstream acceptance rates are not comparable to pre-action abstention. Let B = f(A) and C = g(A,B) at a fixed exogenous context. We allow arbitrary deterministic response tables over a three-valued domain. A verified execution of f at the restored root can identify the corresponding counterfactual value only if relevant inputs and state coincide across executions. An acknowledgement records a past response. It does not promise future reconciliation. Under possible simultaneous stalling, a static downstream certificate still requires target agreement.

For unrestricted tables, retrieve the missing response at the restored root and the downstream response at that root and the resulting child value. If either required entry remains unobserved, two completions can agree on all records and disagree on a persistent target. If both are known and writes are authorized, replacing mismatches is sufficient and minimal. This specialization avoids reconstructing unvisited table entries. It is also reproducible by exact decision-region search with the same independence assumptions.

**Controlled follow-up.** In 480 paired synthetic fixtures with a two-input downstream writer, a misspecified single-parent class issued 372 certificates, of which 133 were wrong. Full-context lookup and an independent DRD implementation each issued 207 certificates with no observed error and 315 reads. Both took identical actions. Including already correct refusals, 304 final states were correct. Removing the completed-response signal reduced certification to 145. When all responses were delayed, both conditions yielded 145. The signal is supplied by the simulator, not validated on a cluster. With a hidden-memory change that deliberately alters every downstream target while keeping every observation identical, all 207 certificates were wrong. No observation-only selector can distinguish this paired construction. This is a falsification test, not an estimate of real incident rates.

### Learning the representation upstream of Exact DRD

We now adopt Exact DRD as the evidence solver. A retrospective audit of the 273 refusals from the 480 two-input episodes found 222 missing only the final response, 25 missing only the intermediate response, and 26 missing both. The latter two categories use the true intermediate value for attribution only. Even with all six answers, each refusal had multiple compatible targets under arbitrary tables. A shared context partition learned on development logs from the same family recovered 190 refusals. This is a retrospective representation test. Transferring that partition to a different family produced 198 incorrect certificates among 397.

For writer j in environment e we assume y = θ_ej(π_j(x_S)), where S is an unknown parent subset, π is a shared partition and θ is environment-specific. Distinct outputs within a trace impose incompatibility edges between projected inputs. Equal outputs do not imply equivalent contexts. Inspired by [incompatibility constraints in automaton identification](https://www.cs.cmu.edu/~mheule/publications/DFA_ICGI.pdf), we retain all canonical colorings of each consistent subset. A joint assignment predicts both the recovery target and archive answers. Exact DRD receives the resulting weighted signatures. The solver cannot use labels of unseen records. A fixed assignment is shared across the entire replay. Candidate enumeration is exponential in scope size and the number of distinct contexts.

**Controlled within-family validation.** A separate [locked protocol](codex_recovery/representation13/lock.md) used 300 new paired seeds per regime. Three environmental writers act in known order, including a transformation of the root after the agent write. We expose candidate fields, one synthetic lag proxy, writer identity and source-group membership. We bound each writer to two inputs and three context classes. Each writer gets six source histories of 14 records plus three local records. All policies have two additional reads and three direct writes available. Correct certification rose from 122/300 for learned parent sets with unpooled tables to 231/300 with all compatible partitions (109 paired wins, no losses). The latter used 46 reads and 102 writes versus 20 and 20. Of 131 initially damaged cases, certified repair rose from 18 to 81. Of the 231 certifications, 150 required no change. The privileged structure reference certified 236. Removing the pre-action input reduced joint certification to 147. These are controlled diagnostics, not cluster outcomes.

**Limits of transfer.** When the last writer changed its partition, 19 of 164 certifications were wrong. Taking a union over the possible identity of one changed writer while retaining its input scope produced zero observed errors among 162 certificates, at the expense of reducing stable-regime coverage to 122. The hidden-memory challenge changed the final target without changing any observation. Every issued certificate was then wrong. A synthetic lag column is not a solution to unobserved state.

### 14.2. Evidence for coupling writer hypotheses

We compare the Cartesian product of writer-specific response models with a union over historical deployment windows of within-window products. Each model transfers input equivalence classes while allowing new class responses. A common deployment window is justified only under synchronized recurrence. We retain Exact DRD. On the held-out family, the learned signatures and the previous per-window partition learner agreed in all 360 comparisons. This isolates coupling as the operative change.

**Confirmed within the synthetic recurrence panel.** For 60 non-affine libraries with four episodes each, valid certificates increased from 175 to 195 (paired difference 8.33 percentage points, cluster bootstrap 95% interval 5.00 to 12.08). End states improved from 197 to 206 correct. With one allowed write the coupled model certified 182 episodes using 79 reads and 58 writes, but only 193 end states were correct.

**Preliminary stress evidence.** Coupling yielded 46 incorrect certificates among 160 under mixed releases. Restricting equality to supplied release groups yielded 179 certificates with no observed errors. Group membership is privileged. On unseen mechanisms 45 of 93 coupled certificates were incorrect. Rolling back payloads through an intercepted transport provides no evidence about live Kubernetes apply semantics. **Pending** deployment provenance, state sufficiency and real STRATUS evaluation.

### 14.3. Scripted rollback on Kubernetes

**Preliminary component evidence.** We ran the saved STRATUS rollback and stack code on one isolated kind cluster (Kubernetes v1.38.0), with scripted actions, a stubbed agent framework, fixed resource identity and rollback validation disabled. Each branch used five fresh namespaces. Both original and exit-checked rollback restored the faulty ConfigMap key in all five simple trials. When a second key received an independent update, both erased it in all five trials despite successful apply. Controls without the faulty action retained it. A separate creation-time last-applied annotation control reproduced the overwrite. In contrast, when RBAC allowed reads but denied patch, the original reported success and popped the action in all five trials. Checked retained it in all five.

Three-way rollback preserved the independent key and restored the faulty key in all five paired trials. A Deployment scaled from zero while the fault was present exposed a second limitation. At least five seconds after three-way repair, all five ready Pods still exposed the faulty environment value. Container identity remained stable. In a subsequent timing intervention, scaling after repair yielded the original value in all five Pods, as did omitting the fault. The same final ConfigMap data and readiness can therefore accompany distinct consumed values. This comparison does not match hidden controller schedules or establish persistence beyond the measured interval.

The strict adapter abstained in all 15 main trials before solver invocation because the required history was unavailable. Guarded write tests used separately supplied plans. These results establish neither a C16 advantage nor real-world incident rates. [Design and traces](codex_recovery/pilot17/README.md) and [scores](codex_recovery/pilot17/scores.txt).

### 14.4. Cold-start recovery under explicit consumption contracts

**Exploratory, real Kubernetes component.** In the previous 15 adapter refusals, every call lacked an attested history and stopped before inference. We retain the historical pathway unchanged. For a closed inventory of direct readers, a new pathway takes the action receipt, source revisions, reader bindings, incarnation continuity, permitted actions and targeted reads of consumed values. The application declares whether it latches, refreshes on request or follows a projection. These contracts are supplied in the study. Kubernetes metadata alone does not establish them.

For each reader, let L be the possible times of its last load and I the exposure interval. A structural edge warrants investigation. If L cannot overlap I and there is no indirect path, the faulty write cannot have affected the retained value. Otherwise, a query can distinguish a retained pre-action value from a consumed faulty value under the two-revision contract. We encode the least disruptive authorized action per compatible assignment in the existing exact decision-region solver. A plan that waits for projection is provisional until verified. For independent binary effects with separate queries and distinct minimal actions, identifying that action requires every unresolved bit. A sufficient but redundant plan may avoid these queries altogether.

In five fresh trials per condition, the method recovered all 15 simple, concurrent-write and single-consumer fixtures. On five further fixtures with five readers each, restarting all readers and our method both achieved five correct end states. Our method restarted five readers versus 25. Measured unavailability summed across readers was 21.24 versus 114.97 consumer-seconds. Median verification latency was **77.82 versus 8.57 seconds** because the selective method waited for volume propagation. It required 249 decision-through-verification kubectl commands versus 110. Inspecting every dependent reader produced the same actions with 20 targeted reads versus ten, but total commands were similar (252 versus 249).

**Follow-up intervention.** A continuous process could refresh its cache during exposure. A different startup reader retained a prior value of a legitimately updated key in the no-fault control. Restarting everything incorrectly advanced this reader in ten of ten trials. Dependency restart recovered all ten with twenty restarts. Filtering exclusively by process continuity missed the refreshed cache in five of five refresh trials. Restricting that exclusion to single-load readers and querying ambiguous effects recovered all ten with ten restarts. Unconditional refresh of potentially affected caches also recovered all ten with ten restarts. It performed five redundant reloads but saved twenty targeted reads. These results support reasoning about consumption time and preservation obligations. They provide no evidence that exact search outperforms a direct implementation on this family. [Protocol](codex_recovery/live18/protocol.md), [intervention](codex_recovery/live18/intervention.md), [metrics](codex_recovery/live18/scores.txt).

**Operational scope.** A separate restricted identity could patch the source but could not recreate consumers. It recovered five source-only and five reloadable cases, and declined all five cases requiring recreation before writing. Six additional paired integration checks exercised the composed implementation. The agent framework remains stubbed. The experiments use one cluster, serial external writes in the exposure window, one replica per reader, known direct bindings, synthetic application state and a 120-second horizon. Readiness was measured by a Pod watch, without service probes. Multi-object execution is not atomic. Neither production provenance nor arbitrary hidden-state recovery has been demonstrated.

### 14.5. Which components were necessary?

**Architecture audit.** Replaying the saved implementation and decision transcripts reconstructs 34 executions of Exact DRD in 66 proposed episodes and ten more in the incarnation ablation. The learned joint representation was absent. All 44 active decisions matched direct rules under the same contracts. These counts were reconstructed after the fact. We instrumented subsequent executions separately.

In three new blocks per condition (a latched reader, a refreshed cache, and a cache without refresh), the composed cold-start implementation, direct rules, fixed-order elimination without DRD, blocked learner imports and exhaustive dependent-reader inspection produced identical plans in all nine comparisons per arm. Each recovered nine episodes using nine restarts, three reloads and fifteen targeted reads. Dependency restart recovered nine using fifteen restarts and no targeted reads. Temporal filtering recovered six. Blanket restart recovered three. The saved rollback component and its checked variant both lost the independent key in all nine. These fixtures intentionally expose independent updates and retained state. They do not estimate population performance.

For independent binary effects, each bit changes the required canonical action and each question reveals only one bit. Exact identification of that signature requires all bits. Direct rules suffice. History-only selection also faces aliasing. Ten identical observable cache contexts split evenly between two outcomes. An exploratory historical consistency filter matched nine startup observations but yielded only a constant response on the supported subset. No evidence establishes learned cross-writer transfer or a distinct advantage for exact search on Kubernetes. [Ablations](codex_recovery/audit19/tally.txt) and [history study](codex_recovery/audit19/history.txt).

**Timing and a first deadline intervention.** The median 77.82 s episode contained 66 s of nominal polling sleeps overlapping asynchronous propagation. Decision-phase commands took 0.61 s. The elapsed fraction attributable solely to controller convergence is unidentified. Two later blocks compared waiting against replacing the projected reader. An empirical deadline filter opted for replacement at 30 s (5.01 and 5.07 s) and waiting at 115 s (90.22 and 69.45 s), saving one restart in each relaxed case. One observation exceeded the previous timing envelope. With one follower the decision reduces to a threshold. This is feasibility evidence only. [Timings](codex_recovery/audit19/costs.txt).

### 14.6. What history can buy, and when an action cannot work

**Interrupted prospective panel.** We used 35 pre-intervention observations from the cold-start policy to learn minimum projections separating empirical response supports. A predicted redundant-action cost below the declared probe cost favors a sufficient intervention without a new probe. The empirical distribution cannot authorize inaction or certify recovery. This branch reuses the partition learner, without cross-writer version coupling or Exact DRD. A failed import led to a restart before handover. Five control trials had already been duplicated. After interruption, five further launched trials lacked records and were left missing. The [locked primary prediction](codex_recovery/unified20/protocol.md) requiring nine paired recoveries is unverified. We recovered 85 of 90 records in the restarted series, including all nine controls.

In the seven observed Full–Direct pairs, each arm recovered all seven, with seven restarts, two reloads and no observed loss of independent state. Decision probes fell from 11 to 4 and decision-through-verification commands from 120 to 113. Both arms used 43 verification commands. Median wall times were 4.54 and 4.10 seconds. An exact-context table and a static policy that restarts new startup readers while inspecting caches each matched the four probes and all seven plans. No incremental benefit of representation learning is established. Conditioning on available pairs can bias these comparisons.

**Exploratory interventions.** A new incarnation at decision time could have started between the inventory and the faulty write. Frozen history then incurred three redundant restarts in four episodes. Periodic auditing missed the first shift and incurred one redundant restart. Direct incurred none. A shared read of two bindings in one container cut four scalar commands to two vector commands with the same four values. An extra pre-write identity check removed a redundant restart for the history policy, at a total of 38 commands including three extra checks versus 37 for the shared rule. The [results](codex_recovery/unified20/results.txt) concern one process at a time.

**Reachability.** In an additional [development intervention](codex_recovery/unified20/footprint.md), the process read both a faulty key and an independently updated key. Under a fixed external schedule and startup-only direct bindings, the target for the former is its pre-write value and for the latter its observed loaded value. After source repair, retaining the process and recreating it can produce only its current vector and the corrected source projection, respectively. If neither equals the target, full information is insufficient under these actions. In the intervening-start case, retention preserved the fault and recreation advanced an independent value. Both the set-based check and a simple rule over the complete action footprint declined before mutation. Both recovered the other two cases. This finding motivates checking collateral effects per binding, including when the overall process was already faulty.

**Local agent integration.** We ran the three sequential STRATUS mitigation tasks with a seeded erroneous action, a concurrent update, fixed observation tools and local Qwen3.5 9B. Traces, submission and arbitrary command generation were unavailable. All four configured runs exceeded the intended iteration limit and are excluded from any claim of bounded completion. A separate guard blocked the fifth model call per agent. No arm completed all tasks under that guard. Direct and Full nevertheless recovered the source and consumer. Original and Checked lost the independent update and left the startup value incorrect. There was one run per arm per configuration. These [observations](codex_recovery/unified20/more.txt) do not constitute a benchmark score.

## 15. Limitations
**Novelty audit.** A reviewer can reproduce the finite robust decision logic using joint inference, standard decision-region determination and an adversarial latency model. With disjoint regions HEC reduces to EC² as described by [Javdani et al.](https://proceedings.mlr.press/v33/javdani14.pdf). The frozen controller does not require variable elimination on these short chains. Neither enumeration nor the small-horizon dynamic program establishes a new general-purpose algorithm. The application-specific contribution being tested is the mapping from reconciliation contracts to required interventions and the boundary at which action identification collapses to target identification. Practical significance remains open.

The toy input provides graph structure, exogenous signals, finite writer support, known intended root, reliable logged answers and writable fields. Kubernetes does not generally expose these. The counting prior, finite query horizon and all-delay guard are substantive restrictions. The system cannot infer persistence from silence in a finite window. Simulated selective accuracy, safety of intermediate states, real rollback success and task success are different outcomes. The local component uses stubs. No original STRATUS benchmark comparison has been completed.

## 16. Remaining experiments
**29 December 2026.** The [pinned source inventory](codex_recovery/unified20/scenarios.json) includes the AIOpsLab Kafka queue mitigation scenario, whose injector modifies a flag within a JSON document. Test the unchanged task separately from a concurrent-update extension. Record the revision served by the flag provider and evidence of actual consumption. Compare with nested three-way repair and shared observations under identical privileges. A separate workload is needed to test transfer.

**Pending.** Pin the upstream repository and AIOpsLab submodule, extend the isolated rollback study to full original and exit-code-corrected STRATUS agents, then compare root repair, three-way rollback, C13 plus wait, protected entropy, EC² and C16 under matched observation, write and validation budgets. Measure workload success, time, steps, token cost, legitimate-change preservation and false certification by scenario. Test bounded response evidence and realistic incomplete traces before stronger claims.

## Scientific claims and evidence
| Claim | Status | Evidence |
|---|---|---|
| Delay guard removes observed primary errors in the specified panel | Confirmed within simulation | [Protocol](codex_recovery/c16_decision/confirm.md), [replay](codex_recovery/validation16/replay.log), [rates](codex_recovery/validation16/rates.txt) |
| Common actions can exist with ambiguous targets under trusted convergence | Conditional theorem and preliminary examples | Sections 8–10, [finite checks](codex_recovery/c16_decision/verify.txt) |
| Delay-robust full-stall identification reduces to target agreement | Conditional theorem | Sections 8–10 |
| Protected entropy gap depends on budget allocation | Preliminary | [paired statistics](codex_recovery/validation16/stats.txt), [matched budgets](codex_recovery/validation16/matched.txt) |
| Shared variables preserve the tested correlations without global enumeration | Preliminary prototype | [tests](codex_recovery/validation16/factors.txt) |
| Missing mechanisms can invalidate certification | Preliminary falsification | [stress](codex_recovery/validation16/stress.txt), [reserved checks](codex_recovery/validation16/reserve.txt) |
| Superiority over original STRATUS, reliable real-world safety, and general novelty | Pending | No such evidence yet |
| Strict coverage gain against early-stopping EC² under common caps | Confirmed within the 960-case simulation | [Protocol](codex_recovery/validation11/protocol.md), [summary](codex_recovery/validation11/summary.txt) |
| Exact action-region search matches coverage with fewer observations | Preliminary independent implementation | [Solver](codex_recovery/validation11/region.py), [results](codex_recovery/validation11/region.txt) |
| Some structural deviations do not affect recovery under trusted response | Conditional result and preliminary stress test | [Witnesses](codex_recovery/validation11/counter.jsonl), [conditional experiment](codex_recovery/validation11/contingent.txt) |
| Full-context lookup and exact DRD agree in the two-writer study | Controlled follow-up, no advantage over DRD | [Protocol](codex_recovery/ident12/protocol.md), [outputs](codex_recovery/ident12/new.txt), [paired checks](codex_recovery/ident12/checks.txt) |
| Learning shared input partitions improves valid certification over scope alone with fixed Exact DRD | Controlled within-family simulation | [Panel](codex_recovery/representation13/fresh.txt), [paired metrics](codex_recovery/representation13/metrics.txt), [audit](codex_recovery/representation13/refusals.jsonl) |
| Window coupling improves valid certification under synchronized recurrence | Conditional synthetic confirmation | [Lock](codex_recovery/transfer14/protocol.md), [results](codex_recovery/transfer14/held.txt), [audit](codex_recovery/transfer14/audit.txt) |
| Transfer to real controller histories | Pending | [Pilot gates](codex_recovery/transfer14/pilot.md) |
| Snapshot overwrite and persistent consumed configuration | Exploratory scripted component study | [Pilot](codex_recovery/pilot17/scores.txt) |
| Cold-start recovery and delayed consumption | Exploratory scripted paired comparisons | [Traces and runner](codex_recovery/live18/README.md) |
| Direct rules reproduce selected actions under independent effects | Reconstructed transcripts and exploratory live ablations | [Audit](codex_recovery/audit19/audit.txt), [new runs](codex_recovery/audit19/tally.txt) |
| Historical preferences reduce some probes but tie simple rules | Incomplete prospective panel and exploratory shift | [Paired results](codex_recovery/unified20/results.txt) |
| A shared restart can make the target unreachable under a restricted action set | Conditional argument and development intervention | [Per-binding readback](codex_recovery/unified20/more.txt) |


## #0022 · Preliminary official pilot, excluded from comparative claims

On the official AIOpsLab TargetPort-1 mitigation task, STRATUS with local Qwen3.5 9B Q4_K_M and an explicit per-executor iteration cap obtained a valid successful submission in 18 steps (TTM 985.13 s). After three failed workload validations, the fourth round corrected the Service port. All 18 rollback invocations saw an empty stack. No evidence from this episode identifies the effect of changing the recovery policy. The single pilot provides neither a suite success rate nor a comparison with the published backbone. Earlier interrupted and runtime-aborted attempts are separately archived. See [checkpoint](codex_recovery/official21/original05.checkpoint.json).

### Official TargetPort subset, exploratory failure analysis

The capped Original agent solved one of three TargetPort episodes. The two failures reached the 30-step limit. In TargetPort-2, seven nonempty rollbacks left newly added memory settings in place despite successful apply messages. Three later rollbacks on one deployment restored the immediately preceding values, which still included the first edit. This field-level audit is post hoc and concerns dependent actions within a single episode. TargetPort-3 exposed a separate recording failure. STRATUS treated unsupported dry-run as no effect, executed a rollout restart and did not log it on the recovery stack. Neither observation identifies the effect of an alternative policy on task success.

### Controlled Kubernetes test, separate from AIOpsLab

In the user-selected exploratory subset (TargetPort-2, TargetPort-3 and the first revoke-auth task), both capped variants failed all three official tasks. Original executed 10, 0 and 2 nonempty rollbacks, respectively. Ours executed none. These divergent trajectories preclude attributing outcome differences to rollback quality.

We therefore tested the same scripted writes and two intervening updates on a separate kind cluster without model inference. Across six paired executions spanning two provisioning modes, Original preserved 0/12 independent updates. Ours preserved 12/12 but refused the Deployment rollback in all six trials. In a separate post-hoc diagnostic, normalizing a missing versus null read-only Pod template timestamp at receipt verification enabled memory cleanup in 6/6 trials while preserving 12/12 updates. All variants restored the Service target port. None removed the rollout restart annotation. These are repeated executions of one schedule with simultaneous independent updates before rollback. They do not estimate benchmark success, effects on live traffic, or gains from representation learning.

### #0023 · Separating observation, identity and recovery policy

We ran a controlled development study on Kubernetes v1.32.2 with real API writes and a BusyBox HTTP service. The first block used two scripted schedules and three oracle-triggered schedules with six methods, each repeated twice in reversed method order. For the latter, a deterministic recovery agent received a single trigger bit after observing its own actions and a filtered stream of committed changes. The transaction boundary was known. No cause, target state or recovery plan was supplied. The primary outcome required the original Deployment and Service UIDs and both normalized specs with independent writes preserved.

In scripted trials, counterfactual replay, reverse per-field writer tracking and three-way diff each succeeded in 4/4 trials, Direct in 2/4, and the two snapshot baselines in 0/4 each. In oracle-triggered trials, replay and writer tracking succeeded in 6/6 each, three-way diff in 4/6, Direct in 2/6, and both snapshot variants in 0/6. HTTP recovered in all 60 trials. The pair of histories with replica snapshots (1,2,2) required different targets because only one contained intervening external writes of 3 and then 2. A function of those three values alone cannot be correct for both histories.

A separate 40-trial diagnostic examined list membership changes. Replay failed in both repetitions of each additional schedule when it treated a changing list as a single value. Identifying elements via Kubernetes OpenAPI list-map keys yielded 2/2 exact recoveries in each schedule. Writer tracking matched these outcomes. On the combined temporal and list challenge, providing the same schema to three-way diff and Direct corrected the environment entry but failed to protect the later external replica assignment. Our evidence supports tracking write history and element identity under the tested assumptions. It does not establish an advantage over an equally informed last-writer rule, recovery of historical side effects, or a benefit from learning. Repetitions reflect fixed schedules rather than independent workloads. These results are separate from end-to-end AIOpsLab evaluation.

### #0024 · When preserving an external write preserves an agent error

Controlled DEV on kind, with a scripted application writer and a fixed recovery trigger,
isolates effects of conditioning on shared latent inputs. Across 40 in-family schedules
the set policy matched all no-action twins versus 28 for field ownership. Removing
training preserved all 40 matches and increased optional reads from 18 to 24.
Under mechanism drift the trained policy matched 2/10 versus 10/10 without training.
Under an excluded slope both matched 4/10. These paired, short schedules provide a
counterexample to ownership sufficiency and to unconditional safety of history pruning.
They establish neither long-horizon generalization nor an advantage over simple
cold inference in recovery accuracy. See codex_recovery/causal24/results.txt.

### #0025 · Robust preferences and the limits of certification

In 120 controlled in-class kind cases across eight settings, a positive frequency
prior reduced optional GETs from 146 to 142 while retaining 69 exact recoveries and
zero erroneous commits. A direct two-sensor frequency rule matched the constrained
decision tree on every live trace. With one read in offline replay, the constraint
forbidding loss of any uniform-policy success prevented reallocating coverage.
The unconstrained frequency rule recovered 56 versus 52 at equal total cost (105).
Hard historical pruning obtained 92 exact outcomes but 26 wrong commits among 118.
Across 15 separate misspecified cases, 7 of 13 guarded commits were wrong even
though no initially correct key became incorrect. The safety metric alone therefore
understates errors. At full budget 41 in-class cases had indistinguishable but
conflicting targets even with both sensors and 10 more lacked access to a sensor.
These are finite-class action identification results for a controlled application
writer with synthetic history and an oracle trigger. They do not establish robustness
to arbitrary shift, long horizons, or an advantage over a simple stopping rule.

### #0026 · What historical trajectories can certify

Under unrestricted switching, any independently consistent past can be appended
to each currently compatible world. History cannot then resolve disagreement
about absolute repairs. In an exploratory audit of 41 such cases from #0025,
26 had a matching historical source according to the evaluator, but no
source-to-target linkage was observed by the policy. Equating recurrence with
compatibility would yield one incorrect decision in 16 seemingly unique cases.

We evaluated a separate additive response model with immutable component provenance
and bounded historical disturbances on kind. Projecting constraints onto the coupled
factual and counterfactual responses certified 54/96 repairs with no wrong submissions
in the declared class, versus 39 using joint-key matching and 45 using equality paths.
Sixteen certifications retained multiple projected worlds at stopping. Uniform and
frequency-based acquisition using the same projection matched all 54 repairs and 43
optional reads. The gain therefore lies in the constraints made available to inference.
The method certified 0/12 after structural changes and 1/12 on unseen response tables.
These controls rely on an instrumented application writer, declared provenance semantics,
and a reversible accumulator. They do not show general transfer to uninstrumented agents.

### #0027 · What transfers to native admission?

Reanalysis of #0026 classifies Uniform and Frequency with transfer as solver ablations.
Independent enumeration of offset assignments followed by local table intersections
matched the full projected pairs on all 96 in-class episodes. At the same 180 recorded
reads both procedures certified 54. Without any linked history only one was certified.
There is evidence for the utility of linked constraints, not a performance advantage
for shortest-path closure. All 12 structural-shift cases lacked a historical row for
the new response component. Adding an evaluator-only pair from that component resolves
the ambiguity. The pair is not available to the original agent.

We separately tested Kubernetes v1.32.2 ResourceQuota admission, with a live no-error
twin for each schedule. Eight schedules were crossed with two observation interfaces.
Restoring only the quota left missing accepted intents in 16/16. A contingent replay
plan matched all 16 twins, using 38 retries including two rejected attempts. A direct
rule reusing status from synchronization achieved the same outcome with 36 retries
and no rejections. The graph-based passive forecast was identified in 10/16. The result
demonstrates recovery under incomplete state information and an important negative
control. The admission law is known and admits a closed form. This does not demonstrate
that historical mechanism learning is required by a native Kubernetes controller.

#### Supplementary mechanism test on kind (development only)

Last-writer recovery is exact for a separable memoryless external response
when the response agrees at the factual and counterfactual inputs. In a
paired scripted test with inputs on both sides of the reference, preserving
the external field succeeded on 18/40 responsive schedules within the assumed
family. All 18 were cases of saturation at both inputs. Propagation with an
optional demand observation succeeded on 40/40. Both retained 40/40 independent
updates. Direct grouping and Exact DRD made identical decisions and queries
on all 120 schedules, including failures. With a single optional sensor, a
query increases decidable mass exactly when at least one response block can
resolve a current ambiguity.

Hard exclusion by historical fit failed under a mechanism change (4/20 exact,
four newly harmful repairs). For nonnegative integer slopes in a clipped linear
response, feasible slope intervals yield a direct alternative to enumeration.
This larger support reduced in-family success from 80/80 to 76/80 and reached
20/20 under drift and 18/20 on the held-out slope, which lies within the larger
family. Two observed pairs remained indistinguishable even given demand. These
are controlled interventions on real Kubernetes objects with a scripted writer.
They isolate an information limit and do not establish a benchmark, learning
or solver advantage. See [protocol and traces](codex_recovery/verify24/README.md).

#### Mechanism discovery versus access to evidence (exploratory)

We induced a small response program from factual input/output windows while
allowing different local parameters in each window. We compared it with a
controller given the correct equation. Among 36 previously analyzed shift
cases, only six targets were identified with the original sensors. Under
additional access to immutable configuration reads recorded by the writer,
the learned program and the supplied equation both yielded 36 correct plans.
Hiding the reference coordinate of newly queried profiles reduced identification
to 13. The improvement thus depends on access to a decisive input. It does
not demonstrate a superior acquisition policy under the original permissions.

On a separate chronological replay, sharing only code across executions
produced 14 correct decisions among 20 drift cases. The baseline given the
correct functional family produced 20. Two feasible expressions disagree
even after demand is observed. A non-reference input separates the remaining
actions in the finite model, but no matched intervention was logged. We
report missing observations separately from abstentions. These are development
replays with no new recovery executions. [Methods and limitations](METHOD.md#discover29).

#### Active measurements under transferred response programs

We distinguish a structural prior from privileged knowledge of outcomes.
A baseline supplied with a capped affine law solved 20/20 historical drift
cases. Direct evaluation over the same learned expressions as Candidate B
solved the same 14/20 as B. On six separately re-executed incidents a single
matched, non-reference measurement enabled six verified recoveries. A
current-only learner also resolved all six with the same access.

We then fixed a small test panel before seed selection, including changes
of structure, parameters, observation noise and interactions. Of 96 functional
tests, B returned 49 correct and five wrong plans and abstained on 42.
Exhaustive single-query search produced identical queries and decisions.
All errors occurred when the transferred support excluded the true response.
The system abstained in every bounded-noise case. These results constrain
claims about both generalization and safety.

In a separate Kubernetes pilot, the learner recovered an effective CPU
request rule from eight dry-run admissions. With only rejection status for
the current incident, it reached the no-fault job state in six of six cases
using five additional queries. Direct reference dry-run also predicted
all six, using six queries without calibration. Full rejection telemetry
obviated additional queries for the learned rule. This small native result
supports feasibility and shows the importance of accounting for calibration.
It establishes neither an acquisition advantage nor end-to-end agent quality.
[Protocol, proofs and limitations](METHOD.md#active30).

#### Which component changes the decision?

**Exploratory follow-up.** We decomposed the 96 previously recorded
functional trials into historical filtering, query selection and release.
All solvers using the transferred expressions receive the same version
space. At unit cost and one query, a universal separator maximizes decidable
mass. In its absence, the exact one-step recursion maximizes the same mass
as direct enumeration. With common weights, outcome sets and tie order,
the two procedures agree on the query and the resulting action, even when
the model is incorrect. We verified identity on every archived trial.
A specialized enumeration scan used 93 µs per decision compared with
209 µs for B after shared table construction and fitting. These are local
CPU measurements, with substantial sensitivity to implementation.

Removing history gave 44 correct and four wrong decisions with 78 queries.
Transferring expressions gave 49 correct and five wrong with 77 queries.
There were ten gains and five losses in correctness. When each policy
could use two measurements, both spent 74 queries within the 63 trials
whose complete response remained in transferred support. Transfer yielded
50 correct versus 43 and neither made an error in this subset. Membership
requires evaluator knowledge. Across all 96 trials, transfer yielded
65 correct and six wrong versus 66 correct and eight wrong. These
comparisons use repeated single-step planning on recorded answers.

One original error followed a change in response structure. Four involved
curves outside the entire program class. For three of these four, there
exists an in-class function matching every permissible answer, including
the demand reading, while differing at the counterfactual input. Coupling
the public history and all admissible measurements proves that no adaptive
policy can guarantee the correct edit in both environments. Requiring
agreement with the entire program class after transfer accepted 37 correct
plans with zero observed errors, yet 21 of these transcripts admit a
different target under a monotone reference.

For a bounded nondecreasing scalar response, the sharp feasible interval
at an unobservable input is determined by the strongest lower observation
to its left and upper observation to its right, including the domain
bounds. With exact measurements, the nearest eligible inputs on each side
suffice to match full-menu identification. Under this contract, 26 of 96
archived responses could be certified with one test and 34 with two.
A fixed ordering and history-guided acquisition both reached these counts.
The weaker modeling assumption sacrifices coverage. We find evidence of
conditional transfer value and a limit on identifiability, with no
demonstrated advantage over equally informed enumeration.
[Derivations, related work and cost controls](METHOD.md#audit31).

### #0032 · Conditional Neural Processes và kiểm toán ngân sách · REFINE

Leave one response law out on #0028 DEV. Categorical CNP maximizes log likelihood of all targets including observations. Replacing its logits by a displacement distribution relative to the closest context output, folded at the domain boundaries, improves 74 to 96 correct of 120 but exactly ties nearest copying. Input centering plus displacement yields 75. The reference input was never seen. No superiority over simple estimators.

### #0033 · Masked conditional recovery · REFORMULATE

Replacing the all-target loss by a leave-one-out loss on factual pairs decreases the centered residual model from 75 to 54/120. Singletons supply no supervision. Restricting test context size to one also yields 54. On the held constant response stratum every target shift is zero, whereas the training pair differences are 16 zeros, 11 ones and three twos. A point conditional distribution inherited from other laws is unreliable.

### #0034 · Mixture over response functions · REFORMULATE

EM on compatible curves leaves 12/120 test contexts with zero mass. Uniform fallback gives 85 correct versus 101 uniform. Reallocating within observable signatures preserves likelihood but changes predictions.

### #0035 · Shared shape prior · REFINE

Positive log-linear weights avoid zero mass. Masked and joint fitting each score 91/120. Curvature alone gets 103. A fixed penalty scores 106 with no additional damage on the scalar endpoint. The variation coefficient changes sign when constants are held out.

### #0036 · Robust action probabilities and synthesis · HOLD

Worst-case posterior action mass over signature reallocations and a hull of priors yields 99/120 at full coverage. At 90 decisions the policy, fixed weights and B-MAP each err four times in expectation. No evidence for superiority.

#### Budget and selection caveat

On #0031, 49/96 (37/63 within P) uses one permitted probe. The two-probe analysis yields 65/96 (50/63 within P). P depends on oracle equivalence to the true response and latent load. Outside P the B versus A gap is −8 at two probes, compared with +7 inside. This post hoc decomposition cannot establish a representation advantage. In a separate exploratory reanalysis of 120 controlled-writer trajectories with only 28 distinct ordered windows, learned priors failed to beat fixed smoothness weights. At 90 selected decisions, robust scoring, fixed weights and B-MAP all made four errors. No independent confirmation or native-controller claim follows.

### #0037 · Information bottleneck and sufficiency

On 120 opened controlled traces, the empirical mode ceiling rose from 106 to 107 with paired history and to 118 with simulated access to the demand meter. Two conflicting pairs remained. On a fresh native quota stress test, curvature improved worst prefix accuracy from 3/8 to 5/8 but introduced one harmful prediction and missed the prespecified criterion. Eight factual and four matched reference traces supplied 32 dependent prefix predictions. Gains were confined to zero background load. Exploratory quota arithmetic using prefix length and denial messages identified 27 targets unanimously and predicted 30 correctly. These are count predictions with known structure, with no evidence of end-to-end recovery superiority. [Audit](../../codex/0037_2026-12-30_information.md).

### #0038 · Recovery-aware observation

In an exploratory kind pilot, eight factual traces and sixteen matched omission twins generated 24 dependent queries. Four traces supported fitting, four tested a different quota setting. Logging all agent responses allowed 8/12 test queries to be resolved. One pre-write read plus a quota receipt resolved 12/12, including six state changes. A fixed first read and conditional information gain tied learned selection. Costs are replay estimates on fully measured traces. No live recovery or independent workflow generalization claim follows. [Report](../../codex/0038_2026-12-30_observation.md).

### #0039 · Adaptive observation under unknown execution

In a locked finite grid of nine headless Service trajectories per workflow, a policy trained on ConfigMaps tied a first-uncached-overwrite rule on every trajectory. GET-first supplied all evidence without monitoring (36/36 dependent query plans, 9/9 executed batches). POST-first with one targeted read resolved 28/36 plans and executed 5/9 batches unaided. A separately measured prior LIST rescued four. This is a terminal selector and annotation test, with no assertion about service routing, general agent success or superiority of learning. [Report](../../codex/0039_2026-12-30_adaptive.md).

### #0040 · Strategic consolidation

The candidate paper direction is theory-first and method-lean: define recoverability over observationally equivalent worlds and feasible counterfactual plans, with evidence availability tied to time. This is an organizing framework, not yet a novel theorem. #0039’s 28/36 online and 32/36 hindsight bounds assume one targeted GET and a query selected uniformly from four subsets; LIST changes the interface and reaches 36/36. The learned policy ties first-unresolved PATCH. Strategy C is conditional on a natural workload census and theorem/related-work audit. Do not claim learned generalization or superiority in the current abstract.

## #0049 · 31/12/2026 · NO-GO pilot trả phí

[Báo cáo](../../codex/0049_2026-12-31_semantic_conflict.md). Không có worker #49. Không gọi API trả phí, không mở lại #48, giữ nguyên pending 0,4223072 USD. Hai cơ hội rollback trên tám episode, không có external writer cùng recovery. Controlled Kubernetes spec 30 ô hợp lệ, Semantic và Three-way cùng 5/6, khác lỗi. ABA invalid trước quyết định, chẩn đoán riêng. Đã dừng control plane riêng, giữ .pilot49. Từ gốc repo chạy python3 research/round_04/codex_recovery/pre49/report.py để kiểm toán. Chưa tích hợp production. Cần đối chiếu billing, kiểm chứng audit đầy đủ và rehearsal miễn phí overlay settlement trước pilot.

Trong thí nghiệm, đích là spec sau khi loại yêu cầu agent và phát lại chương trình ngoài theo thứ tự, đánh giá lại điều kiện đọc. Chỉ chấp nhận nếu đủ lịch sử, binding, hợp đồng chuyển trạng thái và UID, kiểm tra RV nguyên tử rồi đọc lại. Không suy từ status sang an toàn toàn hệ thống. Không học mới. Semantic sửa đúng dependent, từ chối opaque. Một lần mỗi ô, chưa chứng minh ưu thế tổng thể.
