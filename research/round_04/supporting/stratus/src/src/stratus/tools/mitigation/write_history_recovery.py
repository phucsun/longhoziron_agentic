"""Write-history-aware rollback adapter used by the STRATUS recovery dispatch.

The learned/recovery core is reused from the locked #0023 implementation. In
production, writer attribution and event completeness must come from an API
server audit JSONL stream. The explicit smoke path injects a test-only audit
source and is never accepted by a normal run.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import yaml


def _load_research_core():
    effect_dir = next(
        (candidate / "research/round_04/codex_recovery/effect23" for candidate in Path(__file__).resolve().parents if (candidate / "research/round_04/codex_recovery/effect23").is_dir()),
        None,
    )
    if effect_dir is None:
        raise RuntimeError("#0023 recovery core is missing from this source checkout")
    if str(effect_dir) not in sys.path:
        sys.path.insert(0, str(effect_dir))
    from effects import Journal, compile_patch, learner20, normalize, policy  # type: ignore
    from keyed import Keyed  # type: ignore

    return Journal, Keyed, compile_patch, learner20, normalize, policy


Journal, Keyed, compile_patch, learner20, normalize, policy = _load_research_core()


def merge_assignment(shadow, request, response):
    """Replay explicit RFC 7396 assignments including unchanged leaves and whole arrays.

    Only for an externally enforced literal-merge writer contract. Server defaults
    on assigned leaves must be invariant under omission of the agent action.
    """
    from copy import deepcopy
    if not isinstance(request, dict):
        return deepcopy(response)
    if not isinstance(response, dict):
        raise RuntimeError("unverified merge response")
    result = deepcopy(shadow) if isinstance(shadow, dict) else {}
    for key, value in request.items():
        if value is None and key not in response:
            result.pop(key, None)
        elif key in response:
            result[key] = merge_assignment(result.get(key), value, response[key])
        else:
            raise RuntimeError("missing assigned field in merge response")
    return result


class AuditJSONLSource:
    """Incremental reader for complete Kubernetes audit event JSONL records."""

    def __init__(self, path: str, namespace: str, actor: str):
        self.path = Path(path)
        self.namespace = namespace
        self.actor = actor
        self.dedicated = os.getenv("STRATUS_DEDICATED_WRITER") == "1"
        self.request_ids: set[str] = set()
        self._start()

    def bind_response(self, audit_id: str):
        """Only the local write transport may supply a response Audit-Id."""
        if not audit_id:
            raise ValueError("empty response audit id")
        self.request_ids.add(audit_id)

    def _start(self):
        if not self.path.is_file():
            raise RuntimeError(f"audit log is not a readable file: {self.path}")
        self.offset = self.path.stat().st_size

    def read(self) -> list[dict[str, Any]]:
        events = []
        if not self.dedicated and not self.request_ids:
            raise RuntimeError("ambiguous writer: require dedicated principal or response Audit-Id")
        with self.path.open("rb") as f:
            f.seek(self.offset)
            while True:
                line_start = f.tell()
                raw = f.readline()
                if not raw:
                    break
                try:
                    audit = json.loads(raw.decode("utf-8"))
                except json.JSONDecodeError:
                    # A partial trailing record is retried on the next read.
                    self.offset = line_start
                    break
                if audit.get("stage") != "ResponseComplete":
                    continue
                if audit.get("verb") not in {"patch", "update"}:
                    continue
                ref = audit.get("objectRef") or {}
                status = (audit.get("responseStatus") or {}).get("code", 0)
                obj = audit.get("responseObject") or {}
                meta = obj.get("metadata") or {}
                if ref.get("namespace") != self.namespace or not 200 <= int(status) < 300:
                    continue
                if ref.get("subresource") or "dryRun" in audit.get("requestURI", ""):
                    continue
                if not audit.get("auditID") or not meta.get("uid") or "spec" not in obj:
                    continue
                actor = (audit.get("user") or {}).get("username")
                if not actor or audit.get("impersonatedUser"):
                    raise RuntimeError("missing or impersonated audit principal")
                own = actor == self.actor and (self.dedicated or audit["auditID"] in self.request_ids)
                if audit["auditID"] in self.request_ids and not own:
                    raise RuntimeError("response identity mismatch")
                events.append(
                    {
                        "id": audit.get("auditID"),
                        "uid": meta["uid"],
                        "rv": meta.get("resourceVersion"),
                        "spec": obj["spec"],
                        "self": own, "principal": actor,
                        "merge": audit.get("requestObject") if audit["verb"] == "patch" else None,
                    }
                )
            else:
                self.offset = f.tell()
        return events


class MockAuditSource:
    """Test-only observation source that records actual smoke API readbacks."""

    is_mock = True

    def __init__(self):
        self.events: list[dict[str, Any]] = []

    def append_write(self, before: dict[str, Any], after: dict[str, Any]):
        if before["metadata"]["uid"] != after["metadata"]["uid"]:
            raise RuntimeError("smoke write changed UID")
        self.events.append(
            {
                "id": f"mock-audit-{len(self.events) + 1}",
                "uid": after["metadata"]["uid"],
                "rv": after["metadata"].get("resourceVersion"),
                "spec": after["spec"],
                "self": True,
            }
        )

    def read(self) -> list[dict[str, Any]]:
        events, self.events = self.events, []
        return events


class WriteHistoryRecovery:
    def __init__(self, config, audit_source=None, trace_path: str | None = None):
        if not config.namespace:
            raise RuntimeError("Write-history recovery requires a pinned Kubernetes namespace")
        self.config = config
        self.audit_source = audit_source
        if self.audit_source is None:
            path = getattr(config, "audit_log_path", "")
            actor = getattr(config, "audit_actor", "")
            if path and actor:
                self.audit_source = AuditJSONLSource(path, config.namespace, actor)
        if self.audit_source is None:
            raise RuntimeError(
                "Ours requires STRATUS_AUDIT_LOG_PATH with complete write responses and STRATUS_AUDIT_ACTOR; refusing to run without writer history."
            )
        self.trace_path = Path(trace_path or os.path.join(config.output_dir, "recovery_trace.jsonl"))
        self.trace_path.parent.mkdir(parents=True, exist_ok=True)
        self.pending: dict[str, tuple[Any, tuple[str, str, str], dict[str, Any]]] = {}
        self.receipts: dict[int, tuple[tuple[str, str, str], dict[str, Any], dict[str, Any]]] = {}
        self.stack = None
        self._history = None

    def log(self, stage: str, **data):
        row = {"timestamp": time.time(), "stage": stage, "mode": "ours", **data}
        with self.trace_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")

    @staticmethod
    def _kubectl(args: list[str], timeout: float = 30.0) -> dict[str, Any]:
        read_env = None
        if os.getenv("PILOT_AGENT_CONFIG"):
            from pilot46 import env
            read_env = env()
        p = subprocess.run(["kubectl", *args], text=True, capture_output=True, timeout=timeout, env=read_env)
        if p.returncode:
            raise RuntimeError(p.stderr.strip() or f"kubectl {args[0]} failed")
        return json.loads(p.stdout)

    def _get(self, ref: tuple[str, str, str]) -> dict[str, Any]:
        kind, name, namespace = ref
        return self._kubectl(["get", kind.lower(), name, "-n", namespace, "-o", "json"])

    def _ensure_journal(self):
        if hasattr(self, "journal"):
            return
        listing = self._kubectl(["get", "deployments,services,statefulsets,daemonsets", "-n", self.config.namespace, "-o", "json"])
        inventory = []
        for obj in listing.get("items", []):
            meta = obj.get("metadata", {})
            if meta.get("uid") and isinstance(obj.get("spec"), dict):
                inventory.append({"uid": meta["uid"], "name": meta["name"], "kind": obj["kind"], "rv": meta.get("resourceVersion"), "spec": obj["spec"]})
        self.journal = Keyed(inventory)
        self._history = learner20.train()
        self.log("journal_ready", objects=len(inventory), audit_source=type(self.audit_source).__name__ if self.audit_source else None)

    def attach_tool(self, tool):
        self._ensure_journal()
        generate = tool._gen_rollback_commands
        execute = tool._execute_kubectl_command

        def prepare(command, dry_run_result):
            node = generate(command, dry_run_result)
            if len(node.rollback) != 1 or node.rollback[0].command_type != "file":
                raise RuntimeError("Ours only accepts one-object state receipts")
            state = yaml.safe_load(Path(node.rollback[0].content).read_text(encoding="utf-8"))
            meta = state.get("metadata", {})
            kind = state.get("kind", "")
            if kind not in {"Deployment", "Service", "StatefulSet", "DaemonSet"} or meta.get("namespace") != self.config.namespace:
                raise RuntimeError("Ours refuses a resource outside the pinned namespace or supported kinds")
            ref = kind, meta["name"], meta["namespace"]
            before = self._get(ref)
            if (
                before["metadata"]["name"] != meta.get("name")
                or before["metadata"].get("namespace", "default") != meta.get("namespace", "default")
                or normalize(before["spec"]) != normalize(state["spec"])
            ):
                raise RuntimeError("pre-write state receipt does not match live name/namespace/spec")
            self.pending[command] = node, ref, before
            self.log("event_capture_armed", uid=before["metadata"]["uid"], resource=f"{kind}/{meta['name']}")
            return node

        def run(command):
            node, ref, before = self.pending.get(command, (None, None, None))
            result = execute(command)
            if node is not None:
                after = self._get(ref)
                if self.audit_source is not None and getattr(self.audit_source, "is_mock", False):
                    self.audit_source.append_write(before, after)
                if before["metadata"]["uid"] != after["metadata"]["uid"]:
                    raise RuntimeError("UID changed during STRATUS write")
                self.receipts[id(node)] = ref, before, after
                self.pending.pop(command, None)
                self.log("write_receipt", uid=after["metadata"]["uid"], rv=after["metadata"].get("resourceVersion"), changed=normalize(before["spec"]) != normalize(after["spec"]))
            return result

        tool._gen_rollback_commands = prepare
        tool._execute_kubectl_command = run
        self.stack = tool.action_stack

    def attach_rollback(self, rollback_tool):
        self._ensure_journal()
        self.stack = rollback_tool.action_stack

        def recover(argument):
            stack = self.stack
            if stack is None or not stack.stack:
                return "No more actions to rollback."
            if self.audit_source is None:
                self.log("refused", reason="missing audit log with writer attribution")
                return "Recovery refused: configure STRATUS_AUDIT_LOG_PATH and STRATUS_AUDIT_ACTOR for complete writer history."
            node = stack.peek()
            receipt = self.receipts.get(id(node))
            if receipt is None:
                self.log("refused", reason="missing verified write receipt")
                return "Recovery refused: no verified write receipt for the top ActionStack entry."
            ref, _before, written = receipt
            try:
                captured = self.audit_source.read()
                if isinstance(self.audit_source, AuditJSONLSource):
                    uid = written["metadata"]["uid"]
                    own = [e for e in captured if e["uid"] == uid and e["self"]]
                    if len(own) != 1 or own[0]["rv"] != written["metadata"]["resourceVersion"]:
                        raise RuntimeError("ambiguous transaction or unmatched response version")
                for event in captured:
                    if event["uid"] in self.journal.log.initial:
                        if isinstance(self.audit_source, AuditJSONLSource) and not event["self"]:
                            if event["uid"] != uid:
                                continue
                            if os.getenv("STRATUS_LITERAL_MERGE") != "1" or not isinstance(event["merge"], dict):
                                raise RuntimeError("unverified external write semantics")
                            if event["principal"] != os.getenv("STRATUS_MERGE_PRINCIPAL"):
                                raise RuntimeError("external principal outside merge contract")
                            from keyed import encode, decode
                            j = self.journal.log
                            kind = self.journal.kinds[uid]
                            prior = decode(j.shadow[uid], kind, j.shadow[uid])
                            assigned = merge_assignment(prior, event["merge"].get("spec", {}), event["spec"])
                            self.journal.observe(event)
                            j.shadow[uid] = encode(normalize(assigned), kind)
                        else:
                            self.journal.observe(event)
                uid = written["metadata"]["uid"]
                if not any(e[0] for e in self.journal.events[uid]):
                    raise RuntimeError("audit stream contains no agent-owned transition for this UID")
                self.log("event_captured", uid=written["metadata"]["uid"], count=len(captured), sources="mock" if getattr(self.audit_source, "is_mock", False) else "kubernetes-audit")
                live = self._get(ref)
                if live["metadata"]["uid"] != uid:
                    raise RuntimeError("UID guard rejected replaced resource")
                if isinstance(self.audit_source, AuditJSONLSource):
                    last = next(e for e in reversed(captured) if e["uid"] == uid)
                    if last["rv"] != live["metadata"]["resourceVersion"]:
                        raise RuntimeError("incomplete audit suffix or concurrent version change")
                target = self.journal.goal(uid, live["spec"], "ours", self.log)
                ops = compile_patch("ours", uid, live["metadata"]["resourceVersion"], live["spec"], target, self._history)
                self.log("recovery_plan", uid=uid, operations=ops)
                kind, name, namespace = ref
                transport_env = None
                if os.getenv("PILOT_AGENT_CONFIG"):
                    from pilot46 import env
                    transport_env = env()
                patched = subprocess.run(
                    ["kubectl", "patch", kind.lower(), name, "-n", namespace, "--type=json", "-p", json.dumps(ops), "-o", "json"],
                    env=transport_env,
                    text=True,
                    capture_output=True,
                    timeout=30,
                )
                if patched.returncode:
                    raise RuntimeError(f"version-guarded patch rejected: {patched.stderr.strip()}")
                self.log("version_guarded_rollback", uid=uid, rv=live["metadata"]["resourceVersion"], result="accepted")
                readback = self._get(ref)
                if readback["metadata"]["uid"] != uid or normalize(readback["spec"]) != normalize(target):
                    raise RuntimeError("readback postcondition mismatch")
                if stack.peek() is not node:
                    raise RuntimeError("ActionStack changed concurrently; receipt retained")
                stack.pop()
                self.receipts.pop(id(node), None)
                self.log("readback_verified", uid=uid, rv=readback["metadata"].get("resourceVersion"))
                return f"Recovered {kind}/{name} using write history, UID/resourceVersion guard and readback."
            except Exception as exc:
                self.log("refused", reason=f"{type(exc).__name__}: {exc}")
                return f"Recovery refused: {type(exc).__name__}: {exc}"

        rollback_tool._run = recover
