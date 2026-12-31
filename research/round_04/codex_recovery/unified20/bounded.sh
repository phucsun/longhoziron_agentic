#!/bin/bash
set -euC
here=$(cd "$(dirname "$0")" && pwd)
cd "$here"
sha256sum -c agent.lock
mkdir bounded
cd "$here/../../../../.venv-pc17/agent19/stratus"
for arm in original checked direct full; do
    if .venv/bin/python -I -B -c 'import json,sys; sys.exit(len(json.load(open(sys.argv[1]))["usage"])<=12)' "$here/agent/$arm.json"; then
        env -i HOME="$HOME" PATH="$PATH" WSL_INTEROP="${WSL_INTEROP:-}" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" .venv/bin/python -I -B -u "$here/bounded20.py" "$arm" > "../bounded20-$arm.log" 2>&1
        grep '^PILOT' "../bounded20-$arm.log"
    fi
done
