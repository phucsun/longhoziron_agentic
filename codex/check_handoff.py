"""Read-only verification after checkout. No network, cluster or API operations."""
import hashlib
import importlib.util
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[1]
research = root / "research/round_04"
base = research / "codex_recovery"
errors = []
def verify(path, expected=None):
    if not path.is_file():
        errors.append(f"Missing {path}")
    elif expected:
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != expected:
            errors.append(f"SHA256 mismatch {path}")

if sys.version_info < (3, 11):
    sys.exit("Python >=3.11 required")
for name in ("AGENTS.md","CLAUDE.md","RESEARCH_DIRECTIVE.md","RESEARCH_DIRECTIVE_FAILURE.md",
             "codex/README.md","codex/0014_2026-12-28_transfer.md","codex/HANDOFF.md"):
    verify(root/name)
for name in ("METHOD.md","PAPER_DRAFT.md","research_log.md","supporting/stratus/src/uv.lock",
             "supporting/stratus/src/pyproject.toml"):
    verify(research/name)
for name in ("ident12/cluster.sh","ident12/smoke.py","ident12/witness.py","transfer14/pilot.md",
             "parent13/component.py","stratus_audit/probe.py","validation16/replay/codex_recovery/stratus_audit/probe.py"):
    verify(base/name)
verify(base/"validation16/frozen.tgz","674ba1139faddd988ff8daee8ab1e196c671d4cb332e30d4cc95d6a59a7d7b16")
for name in ("transfer14/lock.sha","transfer14/results.sha","stratus_audit/snapshot.sha"):
    manifest = base/name
    lines = manifest.read_text(encoding="utf8").splitlines()
    for line in lines:
        digest, filename = line.split("  ",1)
        if name.endswith("snapshot.sha"):
            suffix = filename.split("/supporting/stratus/src/",1)[1]
            for folder in (research,base/"validation16/replay"):
                verify(folder/"supporting/stratus/src"/suffix,digest)
        else:
            verify(manifest.parent/filename,digest)
    print(name, len(lines), "entries checked")
lfs = research/"supporting/parser_pilot/data/musique_test.json"
if not lfs.is_file() or lfs.stat().st_size != 188203807:
    print("WARNING missing historical MuSiQue data. Run git lfs pull. Not required by #0014.")
else:
    verify(lfs,"90454ef021bd76c58841ce40e9dc2953635d6701246291fbb6d8144d3c995731")
print("Files:", "FAIL" if errors else "OK")
for error in errors:
    print(error)
missing = [x for x in ("resource","yaml","pydantic") if not importlib.util.find_spec(x)]
missing += [x for x in ("bash","kubectl","shasum","diff","python3") if not shutil.which(x)]
print("Offline tools missing:", missing)
print("Cluster tools missing:", [x for x in ("docker","kind","uuidgen") if not shutil.which(x)])
print("No daemon, credentials, cluster or remote tested.")
sys.exit(1 if errors or missing else 0)
