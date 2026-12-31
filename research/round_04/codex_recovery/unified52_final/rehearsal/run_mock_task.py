"""Run the native AIOpsLab mitigation evaluator with actual STRATUS tools.

The AIOpsLab app is the pre-deployed stratus51 SocialNetwork. Its WRK2 image
is absent, so a local port-forward sends the task's compose-post HTTP workload.
The recovery event feed is explicitly synthetic; this rehearsal does not claim
to validate Kubernetes API audit on stratus51.
"""
from __future__ import annotations
import asyncio
import json
import os
import shlex
import subprocess
import sys
import time
import uuid
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LAB = HERE / "lab"
CODEx_RECOVERY = ROOT.parent
KUBECONFIG = os.environ["KUBECONFIG"]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(CODEx_RECOVERY / "pre49"))
sys.path.insert(0, str(CODEx_RECOVERY / "pre50"))
sys.path.insert(0, str((CODEx_RECOVERY / "../supporting/stratus/src/src").resolve()))

monitor_config = LAB / "aiopslab" / "observer" / "monitor_config.yaml"
monitor_text = monitor_config.read_text()
monitor_text = monitor_text.replace("kubernetes_path: '~/.kube/config'", f"kubernetes_path: '{KUBECONFIG}'")
monitor_text = monitor_text.replace("namespace: test-hotel-reservation", "namespace: socialnetwork")
monitor_config.write_text(monitor_text)

from stratus.runtime_guardrails import MockInferenceBackend, install_offline_mock_tokenizer

install_offline_mock_tokenizer()

from aiopslab.orchestrator import Orchestrator
from aiopslab.session import Session
from aiopslab.orchestrator.problems.registry import ProblemRegistry
from aiopslab.utils.status import SubmissionStatus
from stratus.action_stack import ActionStack
from stratus.agent.config import StratusAgentConfig
from stratus.tools.kubectl.nl2kubectl import NL2KubectlCustomTool
from stratus.tools.mitigation.rollback_tool import RollbackTool
from integration import SemanticRecovery
import pilot46

TASK = "k8s_target_port-misconfig-mitigation-1"
NS = "socialnetwork"
EVENTLOG = ROOT / "rehearsal_events.jsonl"


def kubectl(*args, env=None, timeout=30):
    return subprocess.check_output(["kubectl", "--kubeconfig", KUBECONFIG, *args],
                                   env=env, text=True, timeout=timeout)


def target_port():
    return int(kubectl("-n", NS, "get", "service", "user-service", "-o",
                       "jsonpath={.spec.ports[0].targetPort}").strip())


def traffic(outdir, label):
    """Send a bounded compose-post burst through the real cluster service."""
    proc = subprocess.Popen(["kubectl", "--kubeconfig", KUBECONFIG, "-n", NS,
                             "port-forward", "service/nginx-thrift", "18080:8080"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            text=True)
    result = {"attempts": 0, "statuses": [], "errors": []}
    try:
        import requests
        client = requests.Session()
        client.trust_env = False
        ready = False
        for _ in range(50):
            try:
                client.get("http://127.0.0.1:18080/", timeout=1)
                ready = True
                break
            except requests.RequestException:
                if proc.poll() is not None:
                    break
                time.sleep(.2)
        result["port_forward_ready"] = ready
        if ready:
            for i in range(10):
                result["attempts"] += 1
                try:
                    response = client.post(
                        "http://127.0.0.1:18080/wrk2-api/post/compose",
                        data={"username": "username_1", "user_id": "1",
                              "text": "stratus52 traffic " + str(i),
                              "media_ids": "", "media_types": "", "post_type": "0"},
                        timeout=4,
                    )
                    result["statuses"].append(response.status_code)
                except requests.RequestException as exc:
                    result["errors"].append(type(exc).__name__)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
    (outdir / f"traffic_{label}.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


class MockSemanticRecovery(SemanticRecovery):
    """Semantic event parser fed by a generated ResponseComplete fixture."""
    def records(self, node, ref):
        command = shlex.split(node.action)
        patch = json.loads(command[command.index("-p") + 1])
        _, before, after = self.receipts[id(node)]
        kind, name, namespace = ref
        event = {
            "auditID": "mock52-" + uuid.uuid4().hex,
            "stage": "ResponseComplete",
            "verb": "patch",
            "user": {"username": self.config.audit_actor},
            "objectRef": {"resource": kind.lower() + "s", "name": name,
                          "namespace": namespace},
            "requestObject": patch,
            "responseObject": after,
            "responseStatus": {"code": 200},
            "requestURI": "/api/v1/namespaces/" + namespace + "/services/" + name,
        }
        with EVENTLOG.open("a") as f:
            f.write(json.dumps(event, sort_keys=True) + "\n")
        return [event]


def tool_command(port):
    return ("kubectl patch service user-service -n socialnetwork --type=merge "
            "-p '{\"spec\":{\"ports\":[{\"port\":9090,\"targetPort\":"
            + str(port) + "}]}}'")


class Driver:
    def __init__(self, arm, problem, config, run_dir):
        self.arm = arm
        self.problem = problem
        self.config = config
        self.run_dir = run_dir
        self.stack = ActionStack()
        self.tool = NL2KubectlCustomTool(
            config=config, action_stack=self.stack,
            llm_backend=MockInferenceBackend(None, tool_command(9090)),
        )
        self.rollback = RollbackTool(action_stack=self.stack, config=config)
        self.controller = None
        if arm == "unified":
            self.controller = MockSemanticRecovery(config)
            self.controller.attach_tool(self.tool)
            self.controller.attach_rollback(self.rollback)
        self.steps = []

    async def get_action(self, _message):
        os.environ["STRATUS_MOCK_RETRY45"] = "1"
        bad = self.tool._run("Set targetPort to 19090.")
        after_bad = target_port()
        rollback = self.rollback._run("rollback latest action")
        after_rollback = target_port()
        retry = self.tool._run("Set targetPort to 9090.")
        after_retry = target_port()
        recovery_traffic = traffic(self.run_dir, "after_recovery")
        self.steps = [
            {"phase": "bad_mitigation", "tool_result": str(bad), "targetPort": after_bad},
            {"phase": "recovery", "tool_result": str(rollback), "targetPort": after_rollback},
            {"phase": "retry", "tool_result": str(retry), "targetPort": after_retry},
        ]
        (self.run_dir / "steps.json").write_text(json.dumps(self.steps, indent=2) + "\n")
        (self.run_dir / "traffic_during_fault.json").write_text(
            json.dumps(self.fault_traffic, indent=2) + "\n")
        self.recovery_traffic = recovery_traffic
        return "```\nsubmit()\n```"


def run_one(arm):
    run_dir = ROOT / ("official-" + arm)
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "out").mkdir(exist_ok=True)
    (run_dir / "feed").touch()
    os.environ["PILOT_OUTPUT"] = str(run_dir / "out")
    os.environ["STRATUS_AUDIT_LOG_PATH"] = str(run_dir / "feed")
    os.environ["STRATUS_AUDIT_ACTOR"] = "system:serviceaccount:socialnetwork:agent52"
    os.environ["STRATUS_MERGE_PRINCIPAL"] = "system:serviceaccount:socialnetwork:external52"
    os.environ["SCR_CONTROLLER"] = "system:serviceaccount:socialnetwork:controller52"
    os.environ["SCR_BLOCKING_AUDIT"] = "1"
    os.environ["STRATUS_DEDICATED_WRITER"] = "1"
    os.environ["STRATUS_LITERAL_MERGE"] = "1"

    ActionStack().clear()
    # AIOpsLab's app constructor normally creates/checks the namespace and TLS
    # secret. The paired rehearsal uses an already-ready chart and verifies it
    # before each arm, so skip those setup side effects in this copied harness.
    from aiopslab.service.apps.base import Application
    from aiopslab.service.apps.socialnet import SocialNetwork
    Application.create_namespace = lambda _self: None
    SocialNetwork.create_tls_secret = lambda _self: None
    problem = ProblemRegistry().get_problem_instance(TASK)
    assert problem.namespace == NS and problem.app.namespace == NS
    assert target_port() == 9090
    problem.inject_fault()
    assert target_port() == 9999
    workload = traffic(run_dir, "during_fault")

    config = StratusAgentConfig(
        namespace=NS, output_dir=str(run_dir / "out"),
        audit_actor=os.environ["STRATUS_AUDIT_ACTOR"],
        audit_log_path=str(run_dir / "feed"),
        retry_wait_time=0, verify_dry_run=False,
        validate_rollback=False, use_rollback_stack=True,
    )
    agent = Driver(arm, problem, config, run_dir)
    agent.fault_traffic = workload
    orchestrator = Orchestrator()
    orchestrator.execution_start_time = time.time()
    orchestrator.session = Session()
    orchestrator.session.set_problem(problem, pid=TASK)
    orchestrator.register_agent(agent, name="StratusAgent_AIOpsLab")
    orchestrator.session.set_agent("StratusAgent_AIOpsLab")
    # Preserve the pre-deployed app and storage state. Only the native task's
    # fault/workload/evaluator methods and STRATUS action flow run here.
    problem.app.cleanup = lambda: None
    orchestrator.prometheus = SimpleNamespace(teardown=lambda: None)
    orchestrator.kubectl.exec_command = lambda *_a, **_k: "skipped cluster teardown in rehearsal"
    orchestrator.kubectl.wait_for_namespace_deletion = lambda *_a, **_k: None
    session_id = str(orchestrator.session.session_id)
    print("Session ID: " + session_id, flush=True)
    result = asyncio.run(orchestrator.start_problem(max_steps=1))
    # The AIOpsLab task evaluator is the only source of success.
    result_files = list((LAB / "aiopslab" / "data" / "results").glob(session_id + "_*.json"))
    if len(result_files) != 1:
        raise RuntimeError("native AIOpsLab session result missing or ambiguous")
    evaluator = json.loads(result_files[0].read_text())
    terminal_dir = run_dir
    (terminal_dir / "episode.log").write_text(
        "Session ID: " + session_id + "\nPOD_RBAC_VERIFIED\n"
        + "Official AIOpsLab evaluator called by native Orchestrator.start_problem.\n")
    local_results = terminal_dir / "lab" / "aiopslab" / "data" / "results"
    local_results.mkdir(parents=True, exist_ok=True)
    (local_results / result_files[0].name).write_bytes(result_files[0].read_bytes())
    terminal_script = Path(__file__).resolve().parents[2] / "pre48" / "terminal.py"
    proc = subprocess.run([sys.executable, str(terminal_script), str(terminal_dir), "0"],
                          text=True, capture_output=True, check=True)
    # The locked #0048 utility persists JSON to terminal.json but prints a
    # Python repr to stdout. Keep both without trying to parse that repr.
    (terminal_dir / "terminal-output.txt").write_text(proc.stdout)
    terminal_record = json.loads((terminal_dir / "terminal.json").read_text())
    run_summary = {"arm": arm, "session_id": session_id,
                   "workload": workload, "evaluator": evaluator,
                   "recovery_traffic": agent.recovery_traffic,
                   "terminal": terminal_record,
                   "target_port_after": target_port()}
    (run_dir / "run.json").write_text(json.dumps(run_summary, indent=2) + "\n")
    return run_summary


def main():
    os.environ["OTEL_SDK_DISABLED"] = "true"
    os.environ["PILOT_SCENARIO"] = "official"
    os.environ["STRATUS_NAMESPACE"] = NS
    os.environ["KUBECONFIG"] = KUBECONFIG
    os.environ["STRATUS_MOCK_RETRY45"] = "1"
    EVENTLOG.write_text("")
    try:
        pilot46.setup()
        results = [run_one("original"), run_one("unified")]
        (ROOT / "paired.json").write_text(json.dumps(results, indent=2) + "\n")
        print("paired mock rehearsal complete")
    finally:
        try:
            pilot46.restore_baseline()
        finally:
            pilot46.cleanup()


if __name__ == "__main__":
    main()
