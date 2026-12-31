from pathlib import Path
p=Path('../../PAPER_DRAFT.md')
s=p.read_text()
assert 'Action regions under an explicit write budget' not in s
s=s.replace('End-to-end evaluation on STRATUS is pending.', 'On a further 960 simulated episodes, the frozen policy certified 872 recoveries versus 851 for early-stopping EC². An independent exact decision-region solver certified the same 872 episodes with 161 fewer observations. This evidence favors the recovery formulation over a claim of a new search algorithm. End-to-end evaluation on STRATUS is pending.')
s=s.replace('## 10. Theoretical analysis','''### Action regions under an explicit write budget
For a direct intervention budget w, form R_p = {h in H such that F_h(p) = T_h and c(p) ≤ w}. A terminal belief I is accepted if it is contained in some R_p. Compute admissibility before selecting observations. In the full-stall regime each world has one canonical minimal patch, the difference from live. If its cost exceeds w, that world has no successful static action. Otherwise the canonical patch determines its region. With the same live vector, two distinct targets cannot be attained by the same unconditional patch when every writer can stall. Grouping worlds by canonical action is therefore equivalent to grouping by target when all targets are affordable.

## 10. Theoretical analysis''')
s=s.replace('## 11. Experimental protocol','''**Contingent recovery.** For any first intervention and observation, the remaining budget must permit a common continuation within each reachable posterior for guaranteed success. An uninformative silent branch compatible with all disagreeing targets and total future stalling rules out that guarantee. A reliable signal separating those same worlds can make a conditional policy feasible. For example, when the disputed child must be set to 1 or 3 and a trusted observation reveals which writer is present before the deadline, one conditional write suffices. Merely waiting for a signal that may never arrive does not provide this guarantee.

**Decision-relevant deviations.** Under the ordered overwrite contract, a patch is sufficient under a family of deviations exactly when every persistent node retains its deviated target in every compatible world. Necessity follows from persistence. Sufficiency follows by replaying responsive nodes in order. A wrong prediction for a responsive intermediate is harmless if downstream persistent demands are invariant. With no trusted response, a change in any required target value can break the certificate. Two observationally indistinguishable tables can agree on all acquired records and assign different values to a single unvisited replay input. No verifier observing only those records can distinguish them.

## 11. Experimental protocol''')
s=s.replace('## 13. Ablation studies','''### New pre-specified simulation comparison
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

## 13. Ablation studies''')
s=s.replace('## 15. Limitations','''**Localized falsification and timing.** In 409 certified two-edge cases, the analyst allowed an arbitrary change to one first-writer table entry while preserving recorded answers. In 393 cases an alternative first target remained possible. With a responsive first writer and a persistent second writer, the alternatives invalidated the original plan in at least one compatible world in 202 cases. In the other 191 the downstream writer masked every such deviation. With a persistent first writer all 393 admitted counterexamples. With two responsive writers none did, under the stated ordered sweep. These are conditional sensitivity tests, not frequency estimates or known response types in deployment. In a separate diagnostic permitting a root write before certification, observing the first child after one tick identified the target in 10 of 88 previously unresolved stable episodes. No episode had a guaranteed resolution across all response branches. This observation has extra cost and is outside strict evaluation.

## 15. Limitations''')
s=s.replace('The toy input provides','''**Novelty audit.** A reviewer can reproduce the finite robust decision logic using joint inference, standard decision-region determination and an adversarial latency model. With disjoint regions HEC reduces to EC² as described by [Javdani et al.](https://proceedings.mlr.press/v33/javdani14.pdf). The frozen controller does not require variable elimination on these short chains. Neither enumeration nor the small-horizon dynamic program establishes a new general-purpose algorithm. The application-specific contribution being tested is the mapping from reconciliation contracts to required interventions and the boundary at which action identification collapses to target identification. Practical significance remains open.

The toy input provides''')
s+='''\n| Strict coverage gain against early-stopping EC² under common caps | Confirmed within the 960-case simulation | [Protocol](codex_recovery/validation11/protocol.md), [summary](codex_recovery/validation11/summary.txt) |
| Exact action-region search matches coverage with fewer observations | Preliminary independent implementation | [Solver](codex_recovery/validation11/region.py), [results](codex_recovery/validation11/region.txt) |
| Some structural deviations do not affect recovery under trusted response | Conditional result and preliminary stress test | [Witnesses](codex_recovery/validation11/counter.jsonl), [conditional experiment](codex_recovery/validation11/contingent.txt) |
'''
s=s.replace('yet |\n\n| Strict','yet |\n| Strict')
p.write_text(s)
