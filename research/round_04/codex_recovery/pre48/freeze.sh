set -euC
H=research/round_04/codex_recovery/pre48
{ find .runtime48 -type f ! -path '*/__pycache__/*'; printf '%s\n' "$H"/{*.py,*.sh,protocol.md}; } | sort | xargs sha256sum > "$H/overlay.sha256"
