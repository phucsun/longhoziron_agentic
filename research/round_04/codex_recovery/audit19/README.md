# Audit #0019 · Kubernetes, local STRATUS and pilot gates

[Report](../../../../codex/0019_2026-12-29_architecture.md) · [Archived input](../live18/README.md) · [New protocol](protocol.md) · [Live totals](tally.txt) · [Deadline results](costs.txt).

## Recheck without a cluster

Use LF files and the PC environment in #0017. From audit19 run the following.
The scripts read the original #0018 files and the new traces. No edits to
the STRATUS snapshot or previous protocols. The history replay uses recorded
active-value queries only. No control or evaluation readback trains it.

~~~bash
source ../../../../.venv/bin/activate
sha256sum -c SHA256SUMS
python -B audit.py | diff - audit.txt
python -B history.py | diff - history.txt
python -B tally.py
python -B cost_score.py | diff - costs.txt
python -B test_ledger.py | diff - ledger.txt
~~~

The last line of tally.py gives profiled durations in filesystem iteration
order. Compare sorted values. The inference comparison replays #0018 with a
spy and independently replaces the solver with direct rules. It cannot
recover original wall-clock call events. The new experiment counts them
online. The instrumented noLearn arm blocks imports of learn, model and
represent. The profiler also counts calls from the corresponding source paths.

## Reproduction with real effects

Live scripts are bound to the dedicated #0017 kind cluster, private config,
one audited BusyBox image and a disposable application per namespace. Only
run in a fresh copy without live, cost304 and cost305 output directories.
The scripts create new namespaces, perform real writes and scale only their
own Deployments to zero after readback. They never run the benchmark
cleanup scripts. Run `python -I -B runner.py` for 108 independent namespaces
and `python -I -B cost.py` for 10 more. Original and Checked share the
instrumented single-resource STRATUS component from #0018, not a full crew.
The primary full arm is exactly the composed #0018 path with a wrapped
callback. In [live](live) check counters, plan, API status, events, stack and
readback. Log lines from the underlying harness print the mapped arm name.
Use JSON arm fields and filenames for actual assignment. [Cost design](deadline.md)
uses earlier development traces as class proxies. Both plans are observed
up to 120 seconds, even if assessed at 30 seconds. One follower means this
test cannot distinguish the planner from a two-option threshold rule.

## Local smoke on the PC

The separate copy is .venv-pc17/agent19/stratus under the project root,
installed from the LF snapshot with uv sync --frozen and Python 3.12.16.
The Windows executable was Ollama 0.40.26, model qwen3.5:9b Q4_K_M, digest
56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90.
The 8192 context instance reported 5,880,089,148 bytes in VRAM on the RTX
5060 Ti. A redundant Docker image download was canceled. No model purchase.
The temporary private Windows server was stopped. To reproduce, in WSL
start this local-only endpoint on an unused port 11459 in a separate shell.

~~~bash
export OLLAMA_HOST=127.0.0.1:11459 OLLAMA_NO_CLOUD=1 OLLAMA_CONTEXT_LENGTH=8192
export WSLENV=OLLAMA_HOST:OLLAMA_NO_CLOUD:OLLAMA_CONTEXT_LENGTH
ollama.exe serve
~~~

From this directory `bash smoke.sh` tests the two upstream backend factories
on five synthetic questions. WSL and Windows have distinct loopbacks.
local_bridge.py binds WSL 127.0.0.1:11460/v1, accepts only the pinned model
and routes via curl.exe to Windows 127.0.0.1:11459/api/chat. The provider
identifier openai selects the local compatibility protocol. No real key.
The Python socket hook rejects nonlocal connections. It is not an OS-level
network boundary for arbitrary child processes.

`bash smoke.sh --agent` additionally creates a **new real namespace** and
runs only the original rollback task and agent with a preloaded single
ConfigMap snapshot. The transport accepts one apply matching that snapshot.
No generated shell commands, mitigation, benchmark fault or scoring services.
Initial attempt task.json used 80 tokens, no forwarding of stop and default
agent retries. task2.json used 256 tokens, forwarded stop and disabled agent
retries. Both ended with an empty response after a successful mutation.
task3.json used the same setup plus a user turn saying Continue. after an
assistant-ended observation. That is the current bridge. The third task
completed, yet B was overwritten in all three. Keep the unsuccessful attempts.
No claim of 5/5 agent stability. The 5/5 figure in local.txt is transport only.
