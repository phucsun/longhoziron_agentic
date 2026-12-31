# #0018 · Cold-start recovery on kind

[Report](../../../../codex/0018_2026-12-28_cold-start.md) · [Method](../../METHOD.md) · [Protocol](protocol.md) · [Primary and follow-up totals](scores.txt) · [Per-episode metrics](metrics.csv).

## What runs

The integrated entry point is [integrated.py](integrated.py). It composes
the primary runtime, the [consumption interval refinement](retention.patch)
and the [permission checks](access.patch) in a temporary source directory.
The original primary files are preserved to reproduce the comparisons before
each refinement. The permission fixture in access_run.py additionally
impersonates the new namespace's default service account. The composed run
uses the original kind identity with live permission checks. Both operate
only on newly created namespaces. No model, cluster-wide change, credential
export, or invocation of upstream agent scripts.

This is a scripted component, restricted to cluster lhai-38480e55-0. Runtime
requires the LF archive from #0017 at .venv-pc17/clean, its private isolated
kubeconfig under ident12/live.10Xve6dz, the #0017 BusyBox image, and .venv
Python 3.12.16. Source commit 50e4d5e. No automatic fallback to a user's
current Kubernetes context. Before a new study on a different machine,
provision a dedicated cluster and explicitly rebind the private configuration,
node, application digest and archive. Never use a production context.

From this folder, with the project virtual environment active, check the files
and analyze existing traces offline. The scoring scripts do not contact the
API server. verify.py needs the archived solver. Use LF for hashes.

~~~bash
sha256sum -c SHA256SUMS
python -B audit17.py
python -B audit.py
python -B score.py | diff - scores.txt
python -B verify.py
python -B check_joined.py joined
~~~

For a **new live run** on this dedicated cluster only, use a new output path.
The commands below create 12 fresh namespaces and leave the resources in
place. After evaluation, the runner scales only its own newly created
Deployments to zero. Test application output contains randomized dummy data.
Only exec the audited BusyBox application in this closed fixture.

~~~bash
python -B integrated.py new-pairs
python -B check_joined.py new-pairs
~~~

## Trace groups and pairing

* [data](data) contains 75 L1/L2/C episodes, 15 negative cases, 35 multi-reader
  episodes and 70 subsequent hot/quiet episodes. Primary commands were
  `python -B batch.py small` and `python -B batch.py 0`. After the initial
  observations, `python -B follow.py` applied the [separate intervention](intervention.md).
* [rights](rights) contains 30 [restricted identity](access.md) episodes
  run via `python -B access_run.py`. [joined](joined) contains 12 additional
  integration checks. Each stage is separate. Commands refuse to overwrite
  recorded episodes. The batch runners require empty data and rights folders
  for a new campaign. Avoid running simultaneous campaigns on a full node.
* [dev](dev) retains an excluded integration failure. An old terminating
  Pod overlapped the replacement after rollout status. We now distinguish
  active and terminating Pods, require a single active replica, and wait for
  observed readiness. Terminating Pods are still in the outage trace. A
  setup exception before the first namespace creation left no observation.
* The scorer joins a separately run no-fault control by block and reader
  position. Controls and scoring values are never passed to policy.decide.
  verify.py reconstructs proposed decisions using stripped transcripts,
  including only the observations and answers available at decision time.
  This is an interface separation, not an OS sandbox. The code that invokes
  kubectl also records independent evaluation reads. No agent is given log
  access. Readiness, inventory and UID checks apply to every scored branch.

## Metrics

One block per arm per condition, five blocks per condition. Output columns
except median are sums. A successful end state matches all ConfigMap keys,
each active value and readiness within the 120 s limit. The last independent
readback follows verification. Harm counts initially correct fields and
consumer values made wrong. External counts preservation of the independent
source update, vacuous on L1. A restart is observed from incarnation change.
Unnecessary means already correct or recoverable by reload or following the
source within the tested contract, not universally cost dominated. Redundant
reload counts refreshes of a correct value. Queries count adaptive active-value
reads only. Commands include all decision, execution and verification kubectl
invocations, including polling. They exclude setup, scorer and watch. They are
not HTTP request counts. Verify is a subset. Latency spans decision through
verification or refusal. Down is summed consumer-seconds with no Ready,
non-terminating Pod, measured by client watch event arrival. It can exceed
wall time. An interrupted or inconsistent stream is NA. These observations
cannot rule out missed short transitions or measure service traffic loss.
Cert counts verifier acceptance for guarded arms, not STRATUS text output.
Reported text and stack state are retained in the raw files. Read costs,
runtime contention, projection delay and controller scheduling were not held
identical. These are exploratory repeated fixtures on one node.

## Scope

The actor uses real upstream ActionStack and snapshot code via the #0017
loader. Framework wrappers, scope, resource identity and application
contracts are supplied. The cache's active value is a file read via exec,
and explicit reload is an atomic replacement using the restored value. The
following process repeatedly copies a projected volume to its active file.
This measures propagation and uptake in an instrumented workload. It does
not validate an arbitrary service's internal configuration, task success,
a transactional multi-resource rollback, or full STRATUS.
