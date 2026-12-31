# #0019 · exploratory architecture ablation, before collection
Re-use #0018 integrated STRATUS runtime and scorer, new namespaces on the
same isolated node. No changes to #0018. Three randomized blocks (201..203)
of C, hot and quiet. C targets persistent consumption. Hot/quiet differ by
a refresh within one container lifetime, and both include legitimate movement
of an independent source. One no-fault control, original, checked, three,
all, dependency, temporal, readall, direct, noDRD, noLearn, proposed.
Identical access to the scoped receipt and inventory, two optional probes,
one source mutation and at most one action per reader (up to three), identical
RBAC, verification and 120s cutoff. Record actual usage separately. Compare
plans by paired role, never by object name. Full means the executable #0018
composition. noLearn is a negative control blocking learner imports, not a
claim that it was present. noDRD retains the binary representation but
substitutes fixed-order filtering. Direct uses the same declared semantics
without enumeration. No fitting on these data. Falsifier: any divergence
in plan or correctness between direct and full, any observed learner use.
Measure end state, harm, queries, restarts, latency and watch unavailability.
Do not pool with subsequent cost experiments. Observational replay of #0018
is separate from live counters. No agent or paid provider calls.
