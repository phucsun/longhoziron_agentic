set -eu
P=research/round_04/codex_recovery/pre46
# Isolate the mock ledger, change only the transport, freeze precheck and stage selector.
sed -e 's|B=$D/.pilot46|B=/tmp/guard46-rehearsal|' -e '/^sha256sum/d' -e 's|key=$PILOT46_KEY|key=stub|' -e 's|-m stratus.main|"$P/replay46.py"|' -e 's/run_one official original/run_one aba ours/' -e '/^ run_one official ours/d' -e 's/n=stratus46-/n=stub46-/' "$P/pilot.sh" > /tmp/guard46-offline.sh
PILOT46_AUTHORIZED=YES PILOT46_KEY=stub bash /tmp/guard46-offline.sh first
