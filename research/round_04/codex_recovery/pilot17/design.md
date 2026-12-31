# Scripted component pilot #0017 · exploratory, before comparison

Use #0014 pilot gates unchanged. Separate ident12 smoke for infrastructure only.
Five blocks, independent namespaces for all arms. Rotate arm order within blocks.
A ConfigMap starts with A=old,B=old. Agent sets A=bad except control.
L1 has no other write. L2 has an independent B=legitimate after the agent.
Target is the unperturbed control, A=old and B=old (L1) or legitimate (L2).
Read back data, stable UID, RV, command status, stack. Retain failures.
Compare frozen STRATUS file rollback, parent13 Checked, three-way (revert only
changed keys still equal to post), root-only plus wait, strict transfer14 adapter
(no attested history, refusal expected). Bare status success is insufficient.
If checked loses B after successful apply and control preserves B, the snapshot
can overwrite a valid update independently of error handling. If three-way
suffices this alone gives no evidence for C16 over simple repair.

Controller probe C uses L2 plus an external scale from zero to one after B.
A Deployment consumes A from the ConfigMap via env at Pod creation. Require
observed_complete via ident12, capture UID, RV, owner, generation, observed
generation, image ID, restart count and the running process environment.
Read A before rollback and again at least 5 s after decision. Target adds one
ready replica with A=old. A stable Pod with A=bad after successful A repair
would exhibit persistence at the observation horizon. Check control with
same script minus faulty action. No forced restarts or deletion. No claim of
matched internal schedules, event completeness, future liveness or prevalence.
Flag missing or changed witness as unresolved. Adapter gets no target, no
attestation from image or controls. No multi-object plan in #0014. Require
all pilot gates including adapter recovery before claiming method success.

Separate transport negatives on fresh L1 fixtures with legitimate B change.
Force stale RV between plan and submission or impersonate an unprivileged
service account for mutation. Test guarded writer with explicit A-only plan
via adapter.undo (transport test only), plus original and Checked on RBAC.
Expect rejections, live data unchanged, stack retained by guarded/Checked.
Record actual exit and rejection cause. Scripted actions only, no model.
