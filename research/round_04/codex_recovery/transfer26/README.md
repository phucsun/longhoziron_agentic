# #0026 · Transferable historical evidence

[Report](../../../../codex/0026_2026-12-29_transfer.md) · [Theory and literature](../../METHOD.md) · [Locked protocol](protocol.md) · [Results](results.txt) · [Risk curve](risk.svg)

Offline reproduction in this directory with Python 3. To keep generated tables
untouched, run in a working copy including the sibling robust25 directory.
No Kubernetes connection required.

```sh
sha256sum -c lock.sha256
sha256sum episodes.tar.gz
test -d episodes || tar xzf episodes.tar.gz
test -d ../robust25/episodes || tar -C ../robust25 -xzf ../robust25/episodes.tar.gz
python3 collisions.py | diff - collisions.csv
python3 test.py
python3 score.py
python3 summarize.py | diff - results.txt
python3 plot.py | diff - risk.svg
python3 diagnose.py
python3 robust_dev.py
```

Archive SHA256 c654e9531b7a3696ebae705ceb467d7530c93a454c5d321d0c807cebe6919819.
The 41 rows of collisions.csv belong to opened #25, exploratory only. all_m_to_y
uses both sensors even for the two masked cases. allowed_m_u_to_y respects availability.
Each history vector is adjusted raw at inputs 3 and 5. valid_membership and
oracle_link_available inspect the generating mechanism for diagnostics only.
All counts of valid links require an external guarantee absent from #25.
Do not feed them to a recovery policy.

Confirmation stores 108 × (17 method files + archive + twin). Archive contains
history, opaque current keys and setup trace. A method stores before, sequence,
query order, plan, after, decision CPU ns, trigger-to-readback ns and HTTP trace.
The twin stores final data and its own trace. Full tables visible to writer only
by interface convention. This harness does not enforce process isolation.
Commands used kindest/node:v1.32.2, requests and PyYAML with
`python3 collect.py ../../../../.venv-pc17/official21/links26.kube`.
The dedicated cluster was removed after verification. Do not recollect.
lock.sha256 was written before drawing the seed, without an external timestamp.
metrics.csv contains 0/1 offline replays and 2 live except prob and oracle, which
are always offline. The confidence field is only meaningful for prob. results.txt
shows (correct, submitted, harmful, optional GETs), median CPU µs and latency ms,
then correct by group, then the violated arm. Tag preservation is checked in summarize.py.
The curve uses evidence already collected at each budget. No selecting thresholds from
test scores to train a policy. diagnose.py and robust_dev.py are post-lock analyses.
