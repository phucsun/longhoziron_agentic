# #0027 · Consolidation and native ResourceQuota validation

[Report](../../../../codex/0027_2026-12-29_consolidation.md) · [Locked native protocol](native.md) · [Native results](results.txt) · [Per-episode metrics](native.csv) · [Opened #26 diagnoses](drift.csv)

## Reproduction

Offline in this directory using Python 3. Run in a working copy to preserve generated
CSV timestamps. Do not recollect completed episodes.

```sh
sha256sum -c native.sha256
sha256sum native.tar.gz
test -d native || tar xzf native.tar.gz
test -d ../transfer26/episodes || tar -C ../transfer26 -xzf ../transfer26/episodes.tar.gz
python3 score.py | diff - results.txt
python3 audit.py
python3 compare.py
python3 collapse.py
```

Archive SHA256 b7f755ac3a83e5ebf6be13ac8bed9167341c8734a7bb5ec9a05d8e8e6cd15343.
Audit and compare are exploratory and use #0026 recorded rows. CPU timings vary.
In drift.csv full_gets is number of feasible target values after all allowed reads.
linked_pair and current_ref count targets after evaluator-only information interventions.
No extra action on the old cluster. collapse.py checks the unit-cost closed form after lock.
The code for the independent agent audit was transient, with findings in the report.

Native collection used kindest/node:v1.32.2 on a new stratus27quota cluster and
`python3 live.py ../../../../.venv-pc17/official21/quota27.kube` using requests and PyYAML.
No active queue. ResourceQuota spec, status and real rejection messages are in traces.
Each JSON stores conditions (H,L,gap,rich) and receipt sequence, plan, retries, probes,
terminal snapshot, timers and HTTP records. Archive excludes credentials. Each condition
has 12 method namespaces and a separate twin. No cross-namespace quota. The cached
history is a stale-capable status record before a possible external create. The controller
receives no condition labels or twin. Rich uses used parsed from the rejection message.
Code-only withholds that field via Python. Neither arm implies isolation by RBAC. The
synchronized executor sees status, which Fused exploits. Oracle is a scoring reference
only. One invocation per cell, timing descriptive. No independent timestamp on the lock.
