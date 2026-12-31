# Instance and semantics (for an independent oracle)
JSON instance: {"D":5,"delta":int,"Lam":int,"kinds":[kind per mechanism],"thetas":[[theta,...] per mechanism],
 "nsrc":S,"src0":[initial source values],"agent":a,"log":[events in slot order],"latches":[...],"levels":[...]}
Slots are 1..T, at most one write per slot. State after slot p is s[p]; s[0], and s[p] for p<0, is the initial state.
Variables: "s<i>" sources, "l<j>" latches, "v<k>" levels. f = FAM[kind][1](theta, x_tuple, QUIET[kind]) from research/round_04/codex_recovery/graph54/model.py
(you may copy those function definitions; import nothing else).
- log event for a source: {"slot","var":"s0","value","who":"agent"|"ext"}. The counterfactual removes every "agent" event and keeps every "ext" event unchanged.
- latch {"var","slot","mech","reads":[vars],"y"}: written once at its slot; before that its value is 0 in both worlds. Each read r was taken at its own
  hidden position p_r in [slot-1-delta, slot-1]. Factual constraint: f(theta_mech, s[p_r](r)...) = y. Counterfactual value: f(theta_mech, s'[p_r](r)...), same p_r.
- level {"var","mech","reads":[source vars only],"init","writes":[{"slot","value"}]}: factual value at p = last logged write, or init. Init = f(theta, initial sources): this constrains theta.
  Every logged level write is explained by some positions in [slot-1-delta, slot-1], one per read: constrains theta.
  Counterfactual value seen by ONE latch read of a level at position p: f(theta_mech, s'[q_r](r)...), where the q_r are free, independent per read, q_r in [p-Lam-delta, p]. It may differ between two latch reads.
theta is shared by every write of the same mechanism. Every theta vector and position choice satisfying all constraints is a possible world.
Output per latch: the set of possible counterfactual values.
