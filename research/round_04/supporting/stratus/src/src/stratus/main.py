#!/usr/bin/env python
# Copyright contributors to the ITBench project. All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""
StratusAgent main runner module.

This module provides different running modes for the StratusAgent:

1. NAIVE mode:
   - Single execution without Kubernetes validation or retries
   - Set with: export RUN_MODE=NAIVE

2. BLINDLY RETRY mode (TODO):
   - Blindly retry without any validation

3. VALIDATION_RETRY mode (default):
   - Validates Kubernetes cluster health after execution
   - Retries if validation fails, up to MAX_RETRY_ATTEMPTS
   - Set with: export RUN_MODE=VALIDATION_RETRY

Additional configuration options:
- MAX_RETRY_ATTEMPTS: Maximum number of retry attempts (default: 3)
- SLEEP_BETWEEN_RETRIES: Seconds to wait between retries (default: 60)
- VALIDATION_WAIT_TIME: Seconds to wait before validation (default: 10)
- OUTPUT_DIRECTORY: Directory for output files (default: "./stratus_output")

Example usage:
    RUN_MODE=NAIVE python -m src.stratus.main
    RUN_MODE=VALIDATION_RETRY MAX_RETRY_ATTEMPTS=5 python -m src.stratus.main
"""

import asyncio
import argparse
import json
import os
import signal
import sys
import time

from dotenv import load_dotenv

load_dotenv()
_HARD_TIMEOUT_OCCURRED = False


def _arguments(argv=None):
    parser = argparse.ArgumentParser(description="Run STRATUS with bounded episode budgets.")
    parser.add_argument("--recovery-mode", choices=("original", "ours"), default="original")
    parser.add_argument("--mock-llm", action="store_true", help="Run the selected benchmark task with scripted, no-network LLM responses.")
    parser.add_argument("--mock-recovery-fixture", action="store_true", help="Run the standalone recovery fixture instead of a benchmark task.")
    parser.add_argument("--mock-command", default="", help="kubectl command returned by the mock tool backend.")
    parser.add_argument("--mock-command-file", default="", help="File containing the exact kubectl command returned by the mock tool backend.")
    parser.add_argument("--max-runtime-sec", type=float, default=900.0)
    parser.add_argument("--max-retries", type=int, default=3)
    parser.add_argument("--max-tokens", type=int, default=100000)
    parser.add_argument("--max-usd", type=float, default=10.0)
    parser.add_argument("--namespace", default="", help="Pinned namespace for mock smoke or ITBench tools.")
    parser.add_argument("--output-dir", default="./stratus_output")
    args = parser.parse_args(argv)
    if args.max_runtime_sec <= 0 or args.max_retries < 1 or args.max_tokens < 1 or args.max_usd < 0:
        parser.error("runtime/tokens must be positive, retries at least one, and USD non-negative")
    return args


def run():
    """
    Run the crew with configurable validation and retry logic.
    """
    global _HARD_TIMEOUT_OCCURRED
    _HARD_TIMEOUT_OCCURRED = False
    args = _arguments()
    os.environ["STRATUS_RECOVERY_MODE"] = args.recovery_mode
    os.environ["STRATUS_MAX_RUNTIME_SEC"] = str(args.max_runtime_sec)
    os.environ["STRATUS_MAX_TOKENS"] = str(args.max_tokens)
    os.environ["STRATUS_MAX_USD"] = str(args.max_usd)
    os.environ["MAX_RETRY_ATTEMPTS"] = str(args.max_retries)
    os.environ["STRATUS_ALERT_POLL_TIMEOUT_SEC"] = str(min(args.max_runtime_sec, 120.0))
    os.environ["STRATUS_REQUEST_TIMEOUT_SECONDS"] = str(min(args.max_runtime_sec, 120.0))
    # Use the installed price table; never fetch model metadata during an
    # episode or smoke. Calls to configured providers are separate and budgeted.
    os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
    if args.mock_llm:
        os.environ["OTEL_SDK_DISABLED"] = "true"
        # The mock path may use Kubernetes subprocesses, but no Python network.
        def deny_socket_connect(event, _args):
            if event == "socket.connect":
                address = _args[1] if len(_args) > 1 else None
                host = address[0] if isinstance(address, tuple) and address else address
                if host not in {"127.0.0.1", "::1", "localhost"}:
                    raise PermissionError(f"outbound network disabled in --mock-llm mode: {host}")

        sys.addaudithook(deny_socket_connect)
    if args.namespace:
        os.environ["STRATUS_NAMESPACE"] = args.namespace

    def deadline_handler(_signum, _frame):
        global _HARD_TIMEOUT_OCCURRED
        _HARD_TIMEOUT_OCCURRED = True
        raise TimeoutError(f"STRATUS hard runtime limit ({args.max_runtime_sec}s) exceeded")

    previous_handler = signal.signal(signal.SIGALRM, deadline_handler)
    signal.setitimer(signal.ITIMER_REAL, args.max_runtime_sec)
    try:
        return _run_configured(args)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)


def _run_configured(args):
    from stratus.agent.config import retrieve_config_from_env
    from stratus.runtime_guardrails import RequestLedger

    config = retrieve_config_from_env()
    config.max_runtime_sec = args.max_runtime_sec
    config.max_tokens = args.max_tokens
    config.max_usd = args.max_usd
    config.recovery_mode = args.recovery_mode
    config.max_retry_attempts = min(config.max_retry_attempts, args.max_retries)
    config.output_dir = args.output_dir
    config.alert_poll_timeout_sec = min(config.alert_poll_timeout_sec, args.max_runtime_sec)
    config.validate()
    ledger = RequestLedger(os.path.join(config.output_dir, "llm_requests.jsonl"), args.max_tokens, args.max_usd)

    if args.mock_llm:
        for name, value in {
            "PROVIDER_AGENTS": "mock",
            "PROVIDER_TOOLS": "mock",
            "MODEL_AGENTS": "no-network",
            "MODEL_TOOLS": "no-network",
            "URL_AGENTS": "",
            "URL_TOOLS": "",
            "API_KEY_AGENTS": "mock",
            "API_KEY_TOOLS": "mock",
        }.items():
            os.environ.setdefault(name, value)
        from stratus.runtime_guardrails import install_offline_mock_tokenizer

        install_offline_mock_tokenizer()

    from stratus.llm_backends.init_backend import configure_runtime

    if args.mock_llm:
        mock_command = args.mock_command
        if args.mock_command_file:
            from pathlib import Path

            mock_command = Path(args.mock_command_file).read_text(encoding="utf-8").strip()
        configure_runtime(ledger=ledger, mock_llm=True, mock_command=mock_command)
        if args.mock_recovery_fixture:
            from stratus.mock_recovery_smoke import run_mock_recovery_smoke

            results = run_mock_recovery_smoke(config, args.recovery_mode, ledger)
            print(json.dumps({"mock": True, "paid_api_called": False, "results": results}, indent=2))
            return
    else:
        configure_runtime(ledger=ledger, mock_llm=False)
    if os.getenv("BENCHMARK", "ITBench") == "AIOpsLab":
        if args.mock_llm:
            # AIOpsLab's observer package has a checked-in ~/.kube/config path
            # and ignores KUBECONFIG. Pin only that legacy lookup to the
            # explicitly selected benchmark kubeconfig for this process.
            from kubernetes.config import kube_config

            selected_kubeconfig = os.environ.get("KUBECONFIG")
            if not selected_kubeconfig:
                raise RuntimeError("AIOpsLab mock smoke requires KUBECONFIG to point to the isolated benchmark cluster")
            original_loader = kube_config.load_kube_config

            def pinned_loader(config_file=None, *loader_args, **loader_kwargs):
                if config_file and os.path.expanduser(config_file) == os.path.expanduser("~/.kube/config"):
                    config_file = selected_kubeconfig
                return original_loader(config_file=config_file, *loader_args, **loader_kwargs)

            kube_config.load_kube_config = pinned_loader
        from aiopslab.orchestrator import Orchestrator

        from stratus.agent.aiopslab import StratusAgent_AIOpsLab

        orchestrator = Orchestrator()

        problem_id = os.environ.get("TASK_NAME", "misconfig_app_hotel_res-detection-1")
        task_type = next(
            (t for t in ["detection", "mitigation", "analysis", "localization"] if t in problem_id), "unknown"
        )

        orchestrator.agent_name = "StratusAgent_AIOpsLab"  # For init_problem
        problem_desc, _instructs, _apis = orchestrator.init_problem(problem_id)

        if os.getenv("PILOT_SCENARIO"):
            import pilot46
            pilot46.setup()
        wrk_oracle = []
        if "astronomy_shop" not in problem_id.lower():
            if task_type == "detection" or task_type == "mitigation":
                from stratus.tools.oracle.workload import WorkloadOracle

                wrk_oracle = [WorkloadOracle(orchestrator.session.problem.app)]
            print("Skipping WorkloadOracle because this is not a detection or mitigation task.", flush=True)
        else:
            print("Skipping WorkloadOracle because this is an Astronomy Shop problem.", flush=True)

        agent = StratusAgent_AIOpsLab(problem_desc=problem_desc, task_type=task_type, config=config, extra_oracles=wrk_oracle)

        orchestrator.register_agent(agent, name=orchestrator.agent_name)

        try:
            agent.run()
            asyncio.run(orchestrator.start_problem(max_steps=30))
        finally:
            if _HARD_TIMEOUT_OCCURRED:
                agent.stop_event.set()
            else:
                agent.finalize()
    else:
        from stratus.agent.itbench import StratusAgent_ITBench

        structured_unstructured_output_path = os.getenv("STRUCTURED_UNSTRUCTURED_OUTPUT_DIRECTORY_PATH", None)
        if "STRUCTURED_UNSTRUCTURED_OUTPUT_DIRECTORY_PATH" in os.environ and structured_unstructured_output_path:
            config.output_dir = os.getenv("STRUCTURED_UNSTRUCTURED_OUTPUT_DIRECTORY_PATH")
        else:
            config.output_dir = os.path.join(
                config.output_dir,
                os.environ.get("SRE_AGENT_EVALUATION_DIRECTORY", "stratus_eval"),
                os.environ.get("SRE_AGENT_NAME_VERSION_NUMBER", "1"),
                os.environ.get("MODEL_AGENTS").replace("/", "_"),
                os.environ.get("INCIDENT_NUMBER", "1"),
                os.environ.get("EXP_NAME", "1"),
            )

        agent = StratusAgent_ITBench(config)

        agent.run()

        agent.finalize()


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {"topic": "Problem diagnosis and remediation for an IT environment."}
    try:
        from stratus.crew import StratusCrew

        StratusCrew().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")


def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        from stratus.crew import StratusCrew

        StratusCrew().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")


def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {"topic": "Problem diagnosis and remediation for an IT environment."}
    try:
        from stratus.crew import StratusCrew

        results = (
            StratusCrew()
            .crew()
            .test(
                n_iterations=int(sys.argv[1]),
                openai_model_name=sys.argv[2],
                inputs=inputs,
            )
        )

        print(results)
        # Write test results to output
        # write_output({"test_results": results})

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")


if __name__ == "__main__":
    run()
