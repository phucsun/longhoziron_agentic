#!/bin/sh
set -eu
cd "$(dirname "$0")"
test ! -e upstream || { echo 'upstream đã tồn tại, giữ nguyên.'; exit 1; }
git clone --recurse-submodules https://github.com/xlab-uiuc/stratus.git upstream
{
 git -C upstream remote -v
 git -C upstream branch --show-current
 git -C upstream rev-parse HEAD
 git -C upstream status --short
 git -C upstream submodule status --recursive
} > provenance.txt
diff -qr -x .git -x AIOpsLab ../../supporting/stratus/src upstream > comparison.txt || test "$?" = 1
