set -eu
export KUBECONFIG=$PWD/.pilot50/agentconfig
export PYTHONPATH=$PWD/.runtime48:$PWD/research/round_04/codex_recovery/pre49/settlement:$PWD/research/round_04/codex_recovery/pre49:$PWD/research/round_04/codex_recovery/pre50
export PYTHONDONTWRITEBYTECODE=1
py=$PWD/.venv-pc17/agent19/stratus/.venv/bin/python
P=research/round_04/codex_recovery/pre50
export LITELLM_LOCAL_MODEL_COST_MAP=True
for x in AGENTS TOOLS;do
 export PROVIDER_$x=openai MODEL_$x=gpt-4.1-mini-2025-04-14 URL_$x=http://127.0.0.1:1 MAX_TOKENS_$x=2048 SEED_$x=10 TEMPERATURE_$x=0 TOP_P_$x=0.95 API_KEY_$x=stub
done
export OTEL_SDK_DISABLED=true
