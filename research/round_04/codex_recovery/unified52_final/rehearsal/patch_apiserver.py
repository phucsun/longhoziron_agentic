"""Prepare a minimal audit-enabled static-pod manifest from the saved copy."""
from pathlib import Path
import yaml

base = Path(__file__).resolve().parent
doc = yaml.safe_load((base / "kube-apiserver.before52.yaml").read_text())
container = next(c for c in doc["spec"]["containers"] if c["name"] == "kube-apiserver")
args = container["command"]
for arg in (
    "--audit-policy-file=/etc/kubernetes/audit-policy.yaml",
    "--audit-log-path=/var/log/kubernetes/audit-readable.log",
    "--audit-log-maxage=1",
    "--audit-log-maxbackup=1",
    "--audit-log-maxsize=100",
):
    if arg not in args:
        args.append(arg)
container.setdefault("volumeMounts", []).extend([
    {"mountPath": "/etc/kubernetes/audit-policy.yaml", "name": "audit-policy", "readOnly": True},
    {"mountPath": "/var/log/kubernetes", "name": "audit-logs", "readOnly": False},
])
doc["spec"].setdefault("volumes", []).extend([
    {"name": "audit-policy", "hostPath": {"path": "/etc/kubernetes/audit-policy.yaml", "type": "File"}},
    {"name": "audit-logs", "hostPath": {"path": "/var/log/kubernetes", "type": "DirectoryOrCreate"}},
])
(base / "kube-apiserver.audit52.yaml").write_text(yaml.safe_dump(doc, sort_keys=False))
print("prepared audit policy and log mounts")
