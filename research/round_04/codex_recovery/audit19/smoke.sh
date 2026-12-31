#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../../../.venv-pc17/agent19/stratus"
exec env -i HOME="$HOME" PATH="$PATH" WSL_INTEROP="${WSL_INTEROP:-}" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" .venv/bin/python -I -B -u "$here/local_smoke.py" "$@"
