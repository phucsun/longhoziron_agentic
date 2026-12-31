# #0054 confirmation protocol (offline, CPU, no cluster, no API)

Development seeds: 1-9, 100, dev1, dev2, dev3, oracle1-26 (all numbers seen). Confirmation seeds: `c54-0` ... `c54-7`, drawn only after `lock.sha256`.
No case is rejected, conditioned on or replaced. Unit = case; coordinates are nested in cases. Intervals: bootstrap over cases is
not available from the aggregated rows, so shards (8 independent seeds) are the resampling unit for the primary contrasts.

Rules are locked here: `local_k0` is the #0053 post-hoc rule carried to many writes. It was fixed before this confirmation.

Predictions, each can fail:
Budgets. `radius_k*`: at most k violated mechanisms in total, detected ones included. `reserve_r`: detected ones are free, r more may be
undetected. `refuted_only` = reserve 0. `*_tight` adds functional consistency (SAT). `huang` keeps the 2,048-state cap of its paper;
cases above it are refusals and are also counted separately as `failed`.

P1 Exactness. cut+elimination, cut+SAT, plain elimination, SAT, state replay and enumeration never disagree (test54, b=0,1,2 and extended).
   Against the independent oracle (oracle54, seeds c1-c8): 0 unsound; tight variant 0 over-refusals on attributed logs.
P2 Equivalence. On every #0053 case the residual graph is a forest and exact = local = Unified without sensor. In new random and
   fan-in cases: gap(exact - local) = 0 on forests at every budget; gap > 0 somewhere on cyclic graphs; local never unsound.
P3 Soundness under a wrong contract. With one violated mechanism (param, branch, stale), radius_k1 and reserve_1 make 0 wrong commits;
   with two, radius_k2 makes 0. exact_k0 and refuted_only make > 0 in total. One wrong commit of
   radius_k1 under one non-hidden violation falsifies T1/T5 or the code.
P4 Coverage. Under one violation radius_k1 commits more coordinates than exact_k0, and precedent adds coverage:
   changed_right(radius_k1) > changed_right(no_precedent_k1). Price: with a correct contract radius_k1 commits fewer than exact_k0.
P5 Horizon. Same cases, the solver sees only the last h of 1,000 earlier records. Coverage of radius_k1 rises with h, and so does its
   margin over no_precedent_k1 (which still filters parameters with the same records; only the precedent table is removed).
P6 Hidden reads break the guarantee: radius_k1 makes > 0 wrong commits under `hidden`.
P7 Cost. Certified cuts lower the median time of elimination at width >= 8, depth >= 8. No claim of beating SAT is made in advance.
All results are descriptive of this generator; no claim about production workloads.
