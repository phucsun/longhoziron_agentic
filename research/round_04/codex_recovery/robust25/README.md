# #0025 · Robust learning under distribution shift

[Protocol](protocol.md) · [method and proofs](../../METHOD.md) · [report](../../../../codex/0025_2026-12-29_robust.md).
Frozen files in lock.sha256. Seed drawn after hashing. No external timestamp.
Archive SHA256 dbab1bb0911fc9d0ef168d1d8708365411f776b4b21d50fc10254e950755868b.

Run offline in this directory with Python 3, no cluster required.
Use a scratch copy if metrics.csv should remain byte-for-byte untouched.
The scoring script writes metrics.csv. DEV needs ../causal24/raw from the previous archive.

```sh
sha256sum -c lock.sha256
sha256sum episodes.tar.gz
test -d episodes || tar xzf episodes.tar.gz
test -d ../causal24/raw || tar -C ../causal24 -xzf ../causal24/traces.tar.gz
python3 causes.py | diff - causes.csv
python3 dev.py
python3 check.py
python3 score.py | diff - results.txt
python3 analyze.py | diff - comparison.txt
python3 partitions.py
python3 partial_dev.py
python3 verify.py
```

135 cases indexed from zero, 15 per group in schedule order.
For each, archive holds Python-generated paired historical telemetry and two
sensor POST responses. Method JSON holds before, proposed y (null if abstaining),
observed after, query order, decision CPU ns, latency ns and HTTP trace. Twin holds
the no-agent state and trace. Only budget 2 executed online. Oracle reads the twin
offline. Same credentials in harness. No actor isolation or concurrency after trigger.
The per-case history is generated independently of outcomes, not an online learning run.

The original local collection command was
`python3 collect.py ../../../../.venv-pc17/official21/shift25.kube` with requests and
PyYAML, kind stratus25shift, kindest/node:v1.32.2. The cluster was removed after
snapshot and no-job checks. Do not recollect completed data. A new replication
requires a fresh working directory, seed file and a dedicated cluster. An interrupted
in-flight resource creation may conflict on resume. Check existing objects first.
No credentials included in trace.

Independent read-only review recomputed all 10,593 successful HTTP events and
verified per-object resource versions and sensor records. A separate first-sensor
calculation matched uniform, simple, learned and guard across budgets. No independent
timestamping of the lock or random seed. compact.py and partial_dev.py are exploratory,
outside the confirmation protocol. check.py tests deterministic synthetic inputs,
verify.py enumerates binary sensor/target worlds. Neither is a benchmark.
