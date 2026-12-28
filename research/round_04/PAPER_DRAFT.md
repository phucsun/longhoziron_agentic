# 1. Working title
Identifying Common Recovery Actions under Uncertain Controller Dynamics and Delayed Reconciliation

Working draft, 28 December 2026. **Confirmed** denotes a reproduced, pre-specified result on a finite synthetic panel only. **Preliminary** denotes exploratory analyses, including comparisons added after inspecting that panel. **Pending** denotes an untested claim. All artifact links below are relative to this draft.

## 2. Abstract
When a long-horizon agent makes a mistake, restoring its checkpoint may erase legitimate changes. Reverting only the agent's own fields can leave indirect effects intact. We study when a single intervention achieves recovery across observationally compatible dynamics. For ordered controllers, we characterize the values imposed by writers that might not reconcile by a deadline. The resulting distinction between identifying a target and identifying a sufficient action disappears for a static patch when all writers may stall together. We evaluate that conservative regime with adaptive retrieval of historical evidence. In 480 simulated episodes, the frozen conservative method made zero incorrect certifications out of 438 under a delay shift, compared with 91 out of 441 for its timing-dependent predecessor. An exploratory comparison with equally protected model entropy found 13 more exact recoveries with 20 more field writes. The advantage depends on allocation at matched cost. Unmodeled rules can invalidate certificates. On a further 960 simulated episodes, the frozen policy certified 872 recoveries versus 851 for early-stopping EC². An independent exact decision-region solver certified the same 872 episodes with 161 fewer observations. This evidence favors the recovery formulation over a claim of a new search algorithm. End-to-end evaluation on STRATUS is pending.

## 3. Introduction
An agent changes a desired state, controllers react, and an independent operator updates another field. Recovery must separate dependence, effect and necessity. Reading a changed field does not imply a changed output. Even an affected output may converge without intervention. Our question is whether one can identify a minimum-cost common recovery action without identifying all dynamics. We study this question on finite mechanisms before making any claim about real clusters.

## 4. Motivation and illustrative examples
A root should return from 3 to 1. An observed child output 3 is consistent both with copying the root and with returning a fixed external signal 3. The counterfactual targets are 1 and 3. If both writers reconcile in time, restoring only the root works for both. If either writer may stall, no static child value works across both stalled worlds. If only the copy writer can stall, writing 1 suffices, although that extra write is unnecessary in the responsive signal world. These examples separate sufficiency, necessity and per-world optimality.

## 5. Related work
[STRATUS, NeurIPS 2025](https://papers.neurips.cc/paper_files/paper/2025/file/47a6e9e2c3019f13ad94a0f259fe4970-Paper-Conference.pdf) motivates transaction rollback and retry under exclusive writing and faithful undo. We extend the setting to external changes. [RETRO](https://www.usenix.org/legacy/events/osdi10/tech/full_papers/Kim.pdf) motivates selective re-execution. [Partial counterfactual identification](https://proceedings.mlr.press/v162/zhang22ab.html) motivates retaining observationally compatible alternatives. [Decision region determination](https://proceedings.mlr.press/v33/javdani14.html) allows overlapping acceptable decisions. [EC²](https://arxiv.org/abs/1010.3091) motivates a greedy comparison that cuts edges between different targets. [Bucket elimination](https://ics.uci.edu/~dechter/publications/r76A.pdf) provides the inference machinery for a separate small-width graph prototype. We claim neither invention of these principles nor transfer of their approximation guarantees. A comprehensive priority assessment is pending.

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

## 15. Limitations
**Novelty audit.** A reviewer can reproduce the finite robust decision logic using joint inference, standard decision-region determination and an adversarial latency model. With disjoint regions HEC reduces to EC² as described by [Javdani et al.](https://proceedings.mlr.press/v33/javdani14.pdf). The frozen controller does not require variable elimination on these short chains. Neither enumeration nor the small-horizon dynamic program establishes a new general-purpose algorithm. The application-specific contribution being tested is the mapping from reconciliation contracts to required interventions and the boundary at which action identification collapses to target identification. Practical significance remains open.

The toy input provides graph structure, exogenous signals, finite writer support, known intended root, reliable logged answers and writable fields. Kubernetes does not generally expose these. The counting prior, finite query horizon and all-delay guard are substantive restrictions. The system cannot infer persistence from silence in a finite window. Simulated selective accuracy, safety of intermediate states, real rollback success and task success are different outcomes. The local component uses stubs. No original STRATUS benchmark comparison has been completed.

## 16. Remaining experiments
**Pending.** Pin the upstream repository and AIOpsLab submodule, run a dedicated cluster with isolated credentials and resources, reproduce original and exit-code-corrected STRATUS, then compare root repair, three-way rollback, C13 plus wait, protected entropy, EC² and C16 under matched observation, write and validation budgets. Measure workload success, time, steps, token cost, legitimate-change preservation and false certification by scenario. Test bounded response evidence and realistic incomplete traces before stronger claims.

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
