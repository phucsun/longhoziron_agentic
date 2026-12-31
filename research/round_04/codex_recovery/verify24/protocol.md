# 2026-12-29 ICT · #0024 supplementary DEV, before new collection

Question. Does knowing the last writer suffice for selective undo when another writer
responds to the agent? Does Exact DRD change the result once propagation is held fixed?
Challenge the assumption that every external value is exogenous. Recompute the
endogenous value at the restored input using the same latent demand and event order.
Separately challenge hard exclusion by historical fit. Compare an envelope derived
from saturation with an independent analytic implementation. These principles concern
bounded responses in any environment. They survive removal of Kubernetes and STRATUS.

Same scripted writer as #0024, no new domain, API, sensor or benchmark. New reference
x*=2, initial y=0, tag=0. Cross schedules [1], [1,0], [3], [3,4] with u=0..4 and
(manual,react,new0,new1,drift,ood) as in #0024. Shared exogenous demand, schedule,
mechanism and tag=1. After each agent step, read actual x and update y=min(4,a*x+u)
and tag. Train on two other matched histories as before. Use random opaque names,
shuffled arm and case order (seed 2428). Independent resource per arm, one sensor
read permitted, same input records and permissions. Twin omits only agent writes,
runs after decisions, scoring separate. Recovery compares final data after one
version-guarded patch and GET. No other events during recovery. Count exact, harm
(newly wrong previously correct field), tag preserved, abstentions, keys changed,
GETs, CPU and wall time. No retries, no pair replacement, no IID claims.

Owner restores x only. Direct24 uses original learned set and one-step rule.
Ours uses the same learned set with inherited Exact DRD. Cold drops history.
Passive drops sensor from Ours. Envelope retains all nonnegative integer slopes
modulo clipping, ignoring history for safety. Bounds uses interval endpoints with
the same envelope and one-step query rule. All except Owner require full agreement
before any edit. Count DRD entry, actual queries and changes in plan/read pair.
Predeclared predictions on paired schedules
* Ours beats Owner for responsive writers in class with no loss for independent
  writers in class and no new harm in class. Report saturated equality separately.
* Direct24 and Ours have identical actions and queries for each instance.
* Envelope avoids new harm on all six groups but may abstain more. Bounds must
  match its plan and reads. Report all drift and OOD results separately.
* Report sensor value from Passive and historical exclusion from Cold. No claim
  that this known small mechanism implies superiority on general agents.
