# #0056 live protocol (cluster stratus51, namespace async56 only, no paid API)

Development: dev1, dev2 (seen). Confirmation: seeds c56-1, c56-2, c56-3, each 16 Part A and 60 Part B trials, 8 concurrent. No trial is dropped except
pods with a container restart, an unreadable log or no Running status (counted). Trials are the unit; pods in a trial share the source and are not independent.

- **Quiescence:** no new version of any object of the trial (Deployment, ReplicaSet, Pod, ConfigMap) for 3.0 s. Polled every 0.25 s on a watch stream. Timeout 60 s, reported.
  Readiness is a separate measurement, never part of the definition.
- **Order:** resourceVersion (one etcd revision counter on this cluster). Clocks are used only by the fixed-delay baseline and for latency.
- **Read-from is observed:** each source version carries a unique tag which the reader copies (Deployment annotation -> ReplicaSet; ConfigMap value -> container environment).
- **Part A:** 2 bursts of 5 Deployment changes per trial (replicas 0-3; template change with p=.3; gaps 0, .02, .1, .5 s), then quiescence.
- **Part B:** Deployment of 4 pods reads a ConfigMap key into its environment. Agent writes a bad value at deploy+U(-1,3) s; recovery restores the source U(0.5,3) s later.
  1/3 agent only, 1/3 plus one legitimate external update at a random time, 1/3 cold (agent acts 8 s after deploy). Correct decision per pod: replace it iff it latched the bad value.
- **Methods:** restore_and_wait; immediate_read (version current at the Running write); read_at_binding; fixed_delay 0.8 s (best on dev2); restart_all; read_every_pod;
  window_restart and window_then_look (versions current between the binding and Running revisions; replace if all bad, keep if none, otherwise replace / read that pod).
- **Metrics:** bad pods left, needless restarts, pod reads, settle time. The window_then_look decision is also executed online and the pods are read again.

Predictions:
L1 After quiescence every Deployment status equals the formula on current state and the newest ReplicaSet carries the newest tag. Before it, some ReplicaSet writes copy an older tag.
L2 restore_and_wait leaves bad pods in the agent group although every trial is quiescent.
L3 Every latched value is among the versions current between binding and Running. One exception falsifies the window (a cache older than the binding).
L4 immediate_read and read_at_binding both make > 0 errors; fixed_delay does too.
L5 window_then_look: 0 bad pods left, 0 needless restarts, fewer pod reads than read_every_pod; after online execution no pod holds a bad value.
L6 cold group: every method except restart_all and read_every_pod is free of cost and error (no advantage for the window there).
