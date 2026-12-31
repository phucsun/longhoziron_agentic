# Scripted STRATUS rollback on kind · #0017

Exploratory component study on 50e4d5e65e92d398578d08034cdb8109df05d690.
Use LF files. Run `python3 -B score.py` here without cluster access for the table.
See [design](design.md), [additional controls](diagnostic.md) and [report](../../../../codex/0017_2026-12-28_kind.md).
Reproduction requires the original sources adjacent to this directory.
The PC working tree used CRLF. We extracted HEAD via git archive into
.venv-pc17/clean, copied the verified MuSiQue object over its archive pointer,
then copied the new pilot code and design there. We used .venv/bin/python
(CPython 3.12.16, requirements-replay.txt), with git-lfs 3.7.1 and uuidgen
in .venv-pc17/tools/usr/bin. Preserve .venv-pc17 because it contains the
interpreter and private live directory. No global Git configuration changes.

Docker 29.10.2, kind v0.34.0-alpha+a4c7cd678448e6, linux/amd64,
kubectl, kubelet and API server v1.38.0. Run lhai-38480e55-0.
Node gcr.io/k8s-staging-kind/node:v1.38.0 image ID sha256:d9355c0efbe76d6e2c61bc00986953fa048bfdf987cecb4480de8080029ad770.
Controller manager image ID digest sha256:85b358028b034006cf408318d4169e67d83c616c45b678157b9e2d0f6417466f.
BusyBox 1.37.0 index sha256:5b0da975d434fb4475a57a353c505122dffbe8b066b7414a3a4391e20bc41028.
The default kind multi-platform import failed on a missing digest. We used the
amd64 manifest sha256:aa0fa572d0630601cc88d8f42cd617c4703cef2448bef4a1dbfdcd7c64c39e8a.

For an independent run, follow HANDOFF through replay and create a fresh kind
cluster using ident12/cluster.sh. Only use the new run directory and node.
From pilot17, set LIVE to the newly created ../ident12/live.XXXXXXXX directory.
These commands leave resources running. Never publish isolated.yaml.
Use a new output directory so the archived data stay intact.

~~~bash
set -euo pipefail
umask 077
out=$(mktemp -d)
name=$(cat "$LIVE/name")
docker pull busybox:1.37.0
docker image save --platform linux/amd64 busybox:1.37.0 |
  docker exec -i "$name-control-plane" ctr -n k8s.io images import --platform linux/amd64 -
sha256sum -c design.sha
sha256sum -c diagnostic.sha
python -I -B run.py "$LIVE" L1 L2 stale rbac > "$out/static.jsonl"
python -I -B run.py "$LIVE" C > "$out/controller.jsonl"
python -I -B run.py "$LIVE" saved late readonly > "$out/diagnostic.jsonl"
python -I -B run.py "$LIVE" denied > "$out/denied.jsonl"
cp score.py design.md diagnostic.md "$out/"
python -B "$out/score.py"
~~~

In the recorded run, static and controller used separate processes with overlapping
execution. The later diagnostic runs also overlapped controller. Each namespace
has a fresh ConfigMap. The first logger kept 350 stderr characters. The readonly
apply errors were truncated, so denied repeats that intervention with complete
stderr. Keep both, and use denied for patch-specific claims. The final runner
includes these additional cases and full stderr. Smoke data are separate.
Only synthetic values in the test resources. The original stack, snapshot and
rollback methods run via the parent13 loader, with stubbed framework, fixed
resource identity, namespace-scoped kubectl and validate_rollback=False.
The harness checks readback on ConfigMap data only. Three and root_wait use
the same guarded transport, and coincide here. Static cases read immediately.
In C, all arms wait five seconds before the final witness. No health-aware
commit for consumers. The transport negatives inject a plan, never a certificate.
Timing is monotonic in seconds. No watch stream or internal controller memory.
