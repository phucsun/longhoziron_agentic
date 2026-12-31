# #0018 · scripted Kubernetes component study, exploratory

Question: does a source undo plus a plan conditional on actual consumption
recover a bounded observable target without compulsory restarts? Keep C16's
common-action condition. Replace historical writer enumeration only for a
closed inventory of direct, deterministic readers with explicit contracts.
No activation of #0014 attestation. No use of control or scenario labels,
names, scripted order, evaluator reads, future output or fault literals in
inference. Assumptions: single faulty write captured by ActionStack, no ABA,
independent writes to other keys allowed, no unrelated controller, no hidden
consumers, one replica per Deployment, one key per process, fresh namespace,
no changes after plan except reconciliation. Same-key supersession => abstain
if affected readers cannot be reconstructed by refreshing from current root.
Attestation of scope and semantics is supplied by the controlled application
and enforced by spec checks, not inferred from absence of Kubernetes events.

Each comparison uses 5 blocks with an independent namespace per arm. L1 source
only, L2 legitimate independent write after fault, C same plus one startup
reader created in the exposure window. Repeat #0017 with control, STRATUS
original, parent13 Checked, three-way, proposed. Rich blocks: before fault
one startup reader of the changed key, during exposure one startup reader
of that key, one startup reader of a different key, a volume-backed cache
with explicit refresh, and a volume-following reader. Independent update to
a third key. Random names and values. Controls omit only faulty action.
Full comparison: control, three-way alone, root + restart all, structural
restart, temporal restart (omit continuous pre-existing startup readers),
read-all (inspect all dependent consumers, same action contracts), proposed.
Also test proposed on stale root RV and RBAC refusal with real API and stack.
After scoring, scale down only the newly created experiment Deployments to
respect node capacity. Retain all namespaces, objects, logs and #0017.

Predeclare target: final ConfigMap data and each active value agree with
the paired no-fault execution by 120 s after decision start, healthy and
one Ready replica each. Verify health independently of commit. Score early
when all pending actions complete and readings stabilize under the contracts.
For arms with outstanding projection, allow natural propagation to the same
deadline. Snapshot-only arms can end early on permanent mismatch after other
readers settle. Report paired counts, errors and refusals, retention of
external update, harmful changes (correct value made wrong), unnecessary
restarts (already correct or convergent or reloadable under contract),
restart count, ready unavailability from Pod watch, targeted evidence reads,
other API operations and monotonic latency. Report missing watch as unknown.
No service traffic SLA claim. No preference for a plan if it reduces cost at
the expense of an incorrect certificate. Log read-all as strong comparator.
No general advantage if matched by a simpler method. Cold-start checks
repeat five times, not pooled estimates. No simulator or paid model.
