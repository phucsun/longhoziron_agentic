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

import os
import re
import types

from crewai import LLM
from dotenv import load_dotenv

from .litellm_backend import LiteLLMBackend
from stratus.runtime_guardrails import MockInferenceBackend, PilotBatch, BudgetExceeded

load_dotenv()

PILOT = None
REQUEST_LEDGER = None
MOCK_LLM = False
MOCK_COMMAND = ""
MOCK_AGENT_PHASES = {}


def configure_runtime(ledger=None, mock_llm=False, mock_command=""):
    global PILOT, REQUEST_LEDGER, MOCK_LLM, MOCK_COMMAND, MOCK_AGENT_PHASES
    PILOT = None
    if not mock_llm and (os.getenv("STRATUS_BATCH_LEDGER") or PilotBatch.model in (MODEL_AGENTS, MODEL_TOOLS)):
        for role in ("AGENTS", "TOOLS"):
            if (globals()["PROVIDER_"+role], globals()["MODEL_"+role], globals()["URL_"+role],
                globals()["MAX_TOKENS_"+role], globals()["TEMPERATURE_"+role],
                globals()["TOP_P_"+role], globals()["SEED_"+role]) != (
                "openai", PilotBatch.model, "https://api.openai.com/v1", 2048, 0, .95, 10):
                raise BudgetExceeded("pilot configuration mismatch")
        PILOT = PilotBatch(ledger)
    REQUEST_LEDGER = ledger
    MOCK_LLM = bool(mock_llm)
    MOCK_COMMAND = mock_command
    MOCK_AGENT_PHASES = {}


def _mock_agent_completion(messages):
    """Script a bounded CrewAI ReAct exchange for the official harness smoke."""
    text = "\n".join(str(message.get("content", "")) for message in messages)
    lower = text.lower()

    if os.getenv("STRATUS_MOCK_RETRY45") == "1":
        phases = MOCK_AGENT_PHASES
        if "rollback the system to the initial state" in lower:
            if phases.get("attempt") == 1 and not phases.get("pop"):
                phases["pop"] = True
                phases["diagnosis"] = 0
                return 'Thought: Undo the failed mitigation.\nAction: rollback_tool\nAction Input: {"argument":"rollback latest action"}'
            return "Final Answer: Rollback phase complete."
        if "nl2kubectl tool" in lower and "submit" in lower and "always use the get_traces tool first" not in lower:
            if phases.pop("waiting", False):
                return "Final Answer: Mitigation submitted for health validation."
            attempt = phases.get("attempt", 0)
            if attempt >= 2:
                return "Final Answer: Script exhausted."
            phases.update(attempt=attempt + 1, waiting=True)
            port = 19090 if attempt == 0 else 9090
            return ('Thought: Apply the scripted mitigation.\nAction: NL2Kubectl Tool\nAction Input: '
                    '{"nl_query":"Set Service user-service in namespace test-social-network targetPort to %d."}' % port)

    if "rollback the system to the initial state" in lower:
        return "Thought: There is no earlier agent mutation in this episode.\nFinal Answer: No prior recovery action is pending."

    if "always use the get_traces tool first" in lower and "get_traces" in lower:
        phase = MOCK_AGENT_PHASES.get("diagnosis", 0)
        MOCK_AGENT_PHASES["diagnosis"] = phase + 1
        if phase == 0:
            match = re.search(r"namespace ['\"]([^'\"]+)['\"]", text, re.IGNORECASE)
            namespace = match.group(1) if match else os.getenv("STRATUS_MOCK_NAMESPACE", "default")
            return (
                "Thought: I will obtain the benchmark's trace observation before localizing the fault.\n"
                "Action: get_traces\n"
                f'Action Input: {{"namespace":"{namespace}","duration":5}}'
            )
        return "Thought: The trace observation has been collected for this diagnosis.\nFinal Answer: The benchmark fault is localized for mitigation."

    if "nl2kubectl tool" in lower and "submit" in lower:
        phase = MOCK_AGENT_PHASES.get("mitigation", 0)
        MOCK_AGENT_PHASES["mitigation"] = phase + 1
        if phase == 0:
            match = re.search(r"namespace ['\"]([^'\"]+)['\"]", text, re.IGNORECASE)
            namespace = match.group(1) if match else os.getenv("STRATUS_MOCK_NAMESPACE", "test-social-network")
            return (
                "Thought: I will apply the task's service-port repair through STRATUS's Kubernetes tool.\n"
                "Action: NL2Kubectl Tool\n"
                "Action Input: "
                f'{{"nl_query":"Repair the Service user-service in namespace {namespace} by setting its targetPort to 9090."}}'
            )
        return "Thought: The service targetPort now matches the expected backend port. The repair is complete.\nFinal Answer: Set the user-service targetPort to 9090 and verified the Kubernetes write through the STRATUS journal."

    return "Thought: I have completed this scripted smoke step.\nFinal Answer: Smoke step complete."


def _mock_agent_llm(llm):
    def mock_call(self, messages, callbacks=None):
        if callbacks:
            self.set_callbacks(callbacks)
        reservation = REQUEST_LEDGER.begin(self.model, messages, self.max_tokens or self.max_completion_tokens) if REQUEST_LEDGER else None
        answer = _mock_agent_completion(messages)
        if reservation:
            REQUEST_LEDGER.finish(reservation, answer, None, mock=True)
        return answer

    llm.call = types.MethodType(mock_call, llm)
    return llm


def _instrument_agent_llm(llm):
    if REQUEST_LEDGER is None:
        return llm

    def budgeted_call(self, messages, callbacks=None):
        import litellm

        if callbacks:
            self.set_callbacks(callbacks)
        if PILOT:
            return PILOT.chat(messages, API_KEY_AGENTS, stop=self.stop)
        reservation = REQUEST_LEDGER.begin(self.model, messages, self.max_tokens or self.max_completion_tokens)
        params = {
            "model": self.model,
            "messages": messages,
            "timeout": self.timeout,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "n": self.n,
            "stop": self.stop,
            "max_tokens": reservation["max_output_tokens"],
            "presence_penalty": self.presence_penalty,
            "frequency_penalty": self.frequency_penalty,
            "logit_bias": self.logit_bias,
            "response_format": self.response_format,
            "seed": self.seed,
            "logprobs": self.logprobs,
            "top_logprobs": self.top_logprobs,
            "api_base": self.base_url,
            "api_version": self.api_version,
            "api_key": self.api_key,
            "stream": False,
            **self.kwargs,
        }
        params["num_retries"] = 0
        params = {key: value for key, value in params.items() if value is not None}
        try:
            response = litellm.completion(**params)
        except Exception as exc:
            REQUEST_LEDGER.finish(reservation, None, None, error=f"{type(exc).__name__}: {exc}")
            raise
        output = response["choices"][0]["message"]["content"]
        REQUEST_LEDGER.finish(reservation, output, getattr(response, "usage", None))
        return output

    llm.call = types.MethodType(budgeted_call, llm)
    return llm

global PROVIDER_AGENTS, MODEL_AGENTS, URL_AGENTS, API_VERSION_AGENTS, API_KEY_AGENTS, REASONING_EFFORT_AGENTS, SEED_AGENTS, TOP_P_AGENTS, TEMPERATURE_AGENTS, THINKING_AGENTS, THINKING_BUDGET_AGENTS, MAX_TOKENS_AGENTS
global PROVIDER_TOOLS, MODEL_TOOLS, URL_TOOLS, API_VERSION_TOOLS, API_KEY_TOOLS, REASONING_EFFORT_TOOLS, SEED_TOOLS, TOP_P_TOOLS, TEMPERATURE_TOOLS, THINKING_TOOLS, THINKING_BUDGET_TOOLS, MAX_TOKENS_TOOLS

try:
    PROVIDER_AGENTS = os.environ["PROVIDER_AGENTS"]
except KeyError:
    PROVIDER_AGENTS = ""
    print("Unable to find environment variable - PROVIDER_AGENTS.")
    raise

try:
    PROVIDER_TOOLS = os.environ["PROVIDER_TOOLS"]
except KeyError:
    PROVIDER_TOOLS = ""
    print("Unable to find environment variable - PROVIDER_TOOLS.")
    raise

try:
    MODEL_AGENTS = os.environ["MODEL_AGENTS"]
except KeyError:
    MODEL_AGENTS = ""
    print("Unable to find environment variable - MODEL_AGENTS.")
    raise

try:
    MODEL_TOOLS = os.environ["MODEL_TOOLS"]
except KeyError:
    MODEL_TOOLS = ""
    print("Unable to find environment variable - MODEL_TOOLS.")
    raise

try:
    URL_AGENTS = os.environ["URL_AGENTS"].rstrip("/")
except KeyError:
    URL_AGENTS = ""
    print("Unable to find environment variable - URL_AGENTS.")
    raise

try:
    URL_TOOLS = os.environ["URL_TOOLS"].rstrip("/")
except KeyError:
    URL_TOOLS = ""
    print("Unable to find environment variable - URL_TOOLS.")
    raise

try:
    API_KEY_AGENTS = os.environ["API_KEY_AGENTS"]
except KeyError:
    print("Unable to find environment variable - API_KEY_AGENTS.")
    raise

try:
    API_KEY_TOOLS = os.environ["API_KEY_TOOLS"]
except KeyError:
    print("Unable to find environment variable - API_KEY_TOOLS.")
    raise

try:
    SEED_AGENTS = int(os.environ["SEED_AGENTS"])
except KeyError:
    SEED_AGENTS = 10
    print(f"Unable to find environment variable - SEED_AGENT. Defaulting to {SEED_AGENTS}.")

try:
    SEED_TOOLS = int(os.environ["SEED_TOOLS"])
except KeyError:
    SEED_TOOLS = 10
    print(f"Unable to find environment variable - SEED_TOOLS. Defaulting to {SEED_TOOLS}.")

try:
    TOP_P_AGENTS = float(os.environ["TOP_P_AGENTS"])
except KeyError:
    TOP_P_AGENTS = 0.95
    print(f"Unable to find environment variable - TOP_P_AGENTS. Defaulting to {TOP_P_AGENTS}.")

try:
    TOP_P_TOOLS = float(os.environ["TOP_P_TOOLS"])
except KeyError:
    TOP_P_TOOLS = 0.95
    print(f"Unable to find environment variable - TOP_P_TOOLS. Defaulting to {TOP_P_TOOLS}.")

try:
    TEMPERATURE_AGENTS = float(os.environ["TEMPERATURE_AGENTS"])
except KeyError:
    TEMPERATURE_AGENTS = 0.0
    print(f"Unable to find environment variable - TEMPERATURE_AGENTS. Defaulting to {TEMPERATURE_AGENTS}.")
except ValueError as e:
    print("Incorrect TEMPERATURE_AGENTS value:", e)
    raise

try:
    TEMPERATURE_TOOLS = float(os.environ["TEMPERATURE_TOOLS"])
except KeyError:
    TEMPERATURE_TOOLS = 0.0
    print(f"Unable to find environment variable - TEMPERATURE_TOOLS. Defaulting to {TEMPERATURE_TOOLS}.")
except ValueError as e:
    print("Incorrect TEMPERATURE_TOOLS value:", e)
    raise

try:
    REASONING_EFFORT_AGENTS = str(os.environ["REASONING_EFFORT_AGENTS"]).lower()
except KeyError:
    REASONING_EFFORT_AGENTS = ""
    # print(f"Unable to find environment variable - REASONING_EFFORT_AGENTS.")

try:
    REASONING_EFFORT_TOOLS = str(os.environ["REASONING_EFFORT_TOOLS"]).lower()
except KeyError:
    REASONING_EFFORT_TOOLS = ""
    print(f"Unable to find environment variable - REASONING_EFFORT_TOOLS. Setting to {REASONING_EFFORT_TOOLS}.")

try:
    API_VERSION_AGENTS = os.environ["API_VERSION_AGENTS"]
except KeyError:
    API_VERSION_AGENTS = ""
    # print(f"Unable to find environment variable - API_VERSION_AGENTS.")

try:
    API_VERSION_TOOLS = os.environ["API_VERSION_TOOLS"]
except KeyError:
    API_VERSION_TOOLS = ""
    print(f"Unable to find environment variable - API_VERSION_TOOLS. Setting to {API_VERSION_TOOLS}.")

try:
    THINKING_AGENTS = os.environ["THINKING_AGENTS"]
except KeyError:
    THINKING_AGENTS = ""
    print(f"Unable to find environment variable - THINKING_AGENTS. Setting to {THINKING_AGENTS}.")

try:
    THINKING_TOOLS = os.environ["THINKING_TOOLS"]
except KeyError:
    THINKING_TOOLS = ""
    print(f"Unable to find environment variable - THINKING_TOOLS. Setting to {THINKING_TOOLS}.")

try:
    THINKING_BUDGET_AGENTS = int(os.environ["THINKING_BUDGET_AGENTS"])
except KeyError:
    THINKING_BUDGET_AGENTS = 16000
    print(f"Unable to find environment variable - THINKING_BUDGET_AGENTS. Setting to {THINKING_BUDGET_AGENTS}.")

try:
    THINKING_BUDGET_TOOLS = int(os.environ["THINKING_BUDGET_TOOLS"])
except KeyError:
    THINKING_BUDGET_TOOLS = 16000
    print(f"Unable to find environment variable - THINKING_BUDGET_TOOLS. Setting to {THINKING_BUDGET_TOOLS}.")

try:
    MAX_TOKENS_AGENTS = int(os.environ["MAX_TOKENS_AGENTS"])
except KeyError:
    MAX_TOKENS_AGENTS = 16000
    print(f"Unable to find environment variable - MAX_TOKENS_AGENTS. Setting to {MAX_TOKENS_AGENTS}.")

try:
    MAX_TOKENS_TOOLS = int(os.environ["MAX_TOKENS_TOOLS"])
except KeyError:
    MAX_TOKENS_TOOLS = 16000
    print(f"Unable to find environment variable - MAX_TOKENS_TOOLS. Setting to {MAX_TOKENS_TOOLS}.")

if PROVIDER_AGENTS == "watsonx" or PROVIDER_TOOLS == "watsonx":
    try:
        os.environ["WX_PROJECT_ID"]
    except KeyError:
        print("To use WatsonX you must provide the WX_PROJECT_ID environment variable.")
        raise


def get_llm_backend_for_agents():
    if MOCK_LLM:
        return _mock_agent_llm(LLM(model="mock/no-network", api_key="mock", max_tokens=256, timeout=1))
    if PROVIDER_AGENTS.lower() == "rits":
        return _instrument_agent_llm(LLM(
            model=f"openai/{MODEL_AGENTS}",
            base_url=URL_AGENTS,
            api_key="API_KEY",
            api_version=API_VERSION_AGENTS,
            seed=SEED_AGENTS,
            top_p=TOP_P_AGENTS,
            temperature=TEMPERATURE_AGENTS,
            max_tokens=MAX_TOKENS_AGENTS,
            extra_headers={"RITS_API_KEY": API_KEY_TOOLS},
            timeout=float(os.getenv("STRATUS_REQUEST_TIMEOUT_SECONDS", "120")),
        ))
    elif THINKING_AGENTS == "anthropic":
        return _instrument_agent_llm(LLM(
            model=f"{PROVIDER_AGENTS}/{MODEL_AGENTS}",
            base_url=URL_AGENTS,
            api_key=API_KEY_AGENTS,
            api_version=API_VERSION_AGENTS,
            seed=SEED_AGENTS,
            temperature=TEMPERATURE_AGENTS,
            reasoning_effort=REASONING_EFFORT_AGENTS,
            max_tokens=MAX_TOKENS_AGENTS,
            thinking={"type": "enabled", "budget_tokens": int(THINKING_BUDGET_TOOLS)},
            timeout=float(os.getenv("STRATUS_REQUEST_TIMEOUT_SECONDS", "120")),
        ))
    else:
        # Usage example:
        # model="watsonx/meta-llama/llama-3-1-8b-instruct",
        return _instrument_agent_llm(LLM(
            model=f"{PROVIDER_AGENTS}/{MODEL_AGENTS}",
            base_url=URL_AGENTS,
            api_key=API_KEY_AGENTS,
            api_version=API_VERSION_AGENTS,
            seed=SEED_AGENTS,
            top_p=TOP_P_AGENTS,
            temperature=TEMPERATURE_AGENTS,
            reasoning_effort=REASONING_EFFORT_AGENTS,
            max_tokens=MAX_TOKENS_AGENTS,
            timeout=float(os.getenv("STRATUS_REQUEST_TIMEOUT_SECONDS", "120")),
        ))


class PilotTool:
    def inference(self, system_prompt, input, tools=None):
        return PILOT.chat([{"role":"system", "content":system_prompt},
                           {"role":"user", "content":input}], API_KEY_TOOLS, tools=tools)


def get_llm_backend_for_tools():
    if PILOT:
        return PilotTool()
    if MOCK_LLM:
        return MockInferenceBackend(REQUEST_LEDGER, MOCK_COMMAND)
    if PROVIDER_TOOLS.lower() == "rits":
        return LiteLLMBackend(
            provider="openai",
            model_name=MODEL_TOOLS,
            url=URL_TOOLS,
            api_key="API_KEY",
            api_version=API_VERSION_TOOLS,
            seed=SEED_TOOLS,
            top_p=TOP_P_TOOLS,
            temperature=TEMPERATURE_TOOLS,
            reasoning_effort=REASONING_EFFORT_TOOLS,
            max_tokens=MAX_TOKENS_TOOLS,
            thinking_tools=THINKING_TOOLS,
            thinking_budget_tools=THINKING_BUDGET_TOOLS,
            extra_headers={"RITS_API_KEY": API_KEY_TOOLS},
            request_ledger=REQUEST_LEDGER,
        )
    else:
        return LiteLLMBackend(
            provider=PROVIDER_TOOLS,
            model_name=MODEL_TOOLS,
            url=URL_TOOLS,
            api_key=API_KEY_TOOLS,
            api_version=API_VERSION_TOOLS,
            seed=SEED_TOOLS,
            top_p=TOP_P_TOOLS,
            temperature=TEMPERATURE_TOOLS,
            reasoning_effort=REASONING_EFFORT_TOOLS,
            max_tokens=MAX_TOKENS_TOOLS,
            thinking_tools=THINKING_TOOLS,
            thinking_budget_tools=THINKING_BUDGET_TOOLS,
            request_ledger=REQUEST_LEDGER,
        )
