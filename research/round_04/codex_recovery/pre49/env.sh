set -eu
export KUBECONFIG=$PWD/.pilot49/agentconfig
export PYTHONPATH=$PWD/.runtime48:$PWD/research/round_04/codex_recovery/pre49
export PYTHONDONTWRITEBYTECODE=1
py=$PWD/.venv-pc17/agent19/stratus/.venv/bin/python
P=research/round_04/codex_recovery/pre49
export LITELLM_LOCAL_MODEL_COST_MAP=True
