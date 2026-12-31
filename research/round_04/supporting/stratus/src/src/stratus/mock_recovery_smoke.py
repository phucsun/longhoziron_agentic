"""Deterministic, no-network Kubernetes smoke for the recovery dispatch."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import uuid
from pathlib import Path

from stratus.runtime_guardrails import RequestLedger
from stratus.tools.mitigation.write_history_recovery import MockAuditSource, WriteHistoryRecovery


def _run(args, input_text=None, timeout=30):
    result = subprocess.run(["kubectl", *args], text=True, input=input_text, capture_output=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"kubectl {args[0]} failed")
    return result.stdout


def _get_service(namespace: str, name: str) -> dict:
    return json.loads(_run(["get", "service", name, "-n", namespace, "-o", "json"]))


def run_mock_recovery_smoke(config, recovery_mode: str, ledger: RequestLedger) -> list[dict]:
    """Run one benchmark-shaped, isolated service-configuration fixture.

    The fixtures use the same STRATUS NL2Kubectl and RollbackTool code path,
    but do not start AIOpsLab/ITBench or claim official benchmark scores.
    """
    results = []
    fixture_names = (
        "aiopslab_style_service_port_misconfiguration"
        if recovery_mode == "ours"
        else "itbench_style_service_config_rollback",
    )
    for fixture in fixture_names:
        namespace = f"stratus43-{uuid.uuid4().hex[:10]}"
        service_name = "write-history-smoke"
        output_dir = Path(config.output_dir) / f"mock-{recovery_mode}-{fixture}"
        output_dir.mkdir(parents=True, exist_ok=True)
        created_namespace = False
        try:
            _run(["create", "namespace", namespace])
            created_namespace = True
            manifest = {
                "apiVersion": "v1",
                "kind": "Service",
                "metadata": {"name": service_name, "namespace": namespace},
                "spec": {"type": "ClusterIP", "ports": [{"name": "http", "protocol": "TCP", "port": 8080, "targetPort": 8080}], "selector": {"app": "none"}},
            }
            _run(["create", "-f", "-"], json.dumps(manifest))

            run_config = config.model_copy(deep=True)
            run_config.namespace = namespace
            run_config.output_dir = str(output_dir)
            run_config.recovery_mode = recovery_mode
            run_config.use_rollback_stack = True
            before = _get_service(namespace, service_name)
            patch = {"spec": {"ports": [{"name": "http", "protocol": "TCP", "port": 8080, "targetPort": 8081}]}}
            command = "kubectl patch service {} -n {} --type=merge -p {}".format(
                service_name, namespace, shlex.quote(json.dumps(patch, separators=(",", ":")))
            )
            # The smoke goes through StratusCrew's actual tool factories and
            # rollback task dispatch. Provider placeholders are never sent.
            for key, value in {
                "PROVIDER_AGENTS": "mock",
                "PROVIDER_TOOLS": "mock",
                "MODEL_AGENTS": "no-network",
                "MODEL_TOOLS": "no-network",
                "URL_AGENTS": "",
                "URL_TOOLS": "",
                "API_KEY_AGENTS": "mock",
                "API_KEY_TOOLS": "mock",
            }.items():
                os.environ.setdefault(key, value)
            from stratus.crew import StratusCrew
            from stratus.llm_backends.init_backend import configure_runtime

            configure_runtime(ledger=ledger, mock_llm=True, mock_command=command)
            controller = None
            if recovery_mode == "ours":
                controller = WriteHistoryRecovery(run_config, audit_source=MockAuditSource())
            crew = StratusCrew(config=run_config, recovery_controller=controller)
            stack = crew.action_stack
            stack.clear()
            tool = crew._kubectl_tool()
            rollback = crew.sre_rollback_task().tools[0]

            tool_result = tool._run(
                nl_query=f"For the {fixture} smoke fixture, update Service {service_name} in {namespace} to target port 8081."
            )
            if "failed" in tool_result.lower() or not stack.stack:
                raise RuntimeError(f"mock LLM write was not executed: {tool_result}")
            changed = _get_service(namespace, service_name)
            if changed["spec"]["ports"][0]["targetPort"] != 8081:
                raise RuntimeError("mock LLM write did not change the Service targetPort")

            rollback_result = rollback._run("smoke")
            readback = _get_service(namespace, service_name)
            recovered = readback["spec"]["ports"][0]["targetPort"] == before["spec"]["ports"][0]["targetPort"]
            if not recovered:
                raise RuntimeError(f"postcondition readback failed: {rollback_result}")
            results.append({"fixture": fixture, "namespace": namespace, "mode": recovery_mode, "write": "ok", "rollback": rollback_result, "readback": "verified"})
        finally:
            if created_namespace:
                # Delete only the unique namespace created by this smoke run.
                subprocess.run(["kubectl", "delete", "namespace", namespace, "--wait=false"], text=True, capture_output=True, timeout=30)
    return results
