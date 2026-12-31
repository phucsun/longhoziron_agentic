"""Isolated test credentials for the free #0052 stratus51 rehearsal."""
import json
import os
import shlex
import subprocess
import tempfile
from pathlib import Path

NS = "socialnetwork"
AGENT = "agent52"
EXTERNAL = "external52"
temp = None


def setup():
    global temp
    temp = tempfile.TemporaryDirectory(prefix="pilot52-")
    base = ["kubectl", "--kubeconfig", os.environ["KUBECONFIG"], "-n", NS]
    def k(*args):
        return subprocess.check_output(base + list(args), text=True, timeout=25)
    k("create", "role", "pilot52-writer", "--verb=get,list,patch",
      "--resource=services,deployments.apps,statefulsets.apps,daemonsets.apps")
    k("create", "role", "pilot52-agent-pods", "--verb=get,list", "--resource=pods")
    k("create", "sa", AGENT)
    k("create", "sa", EXTERNAL)
    k("create", "rolebinding", "pilot52-agent-pods", "--role=pilot52-agent-pods",
      "--serviceaccount=" + NS + ":" + AGENT)
    for name in (AGENT, EXTERNAL):
        k("create", "rolebinding", "pilot52-" + name, "--role=pilot52-writer",
          "--serviceaccount=" + NS + ":" + name)
        cfg = json.loads(k("config", "view", "--minify", "--raw", "-o", "json"))
        token = k("create", "token", name, "--duration=20m").strip()
        cfg["users"][0]["user"] = {"token": token}
        cfg["contexts"][0]["context"]["namespace"] = NS
        path = Path(temp.name) / name
        path.write_text(json.dumps(cfg))
        who = subprocess.check_output(["kubectl", "--kubeconfig", str(path), "auth", "whoami", "-o", "json"], text=True)
        expected = "system:serviceaccount:" + NS + ":" + name
        if json.loads(who)["status"]["userInfo"]["username"] != expected:
            raise RuntimeError("pilot identity mismatch")
    config_path = str(Path(temp.name) / AGENT)
    for verb, resource, expected in (("get", "pods", "yes"), ("list", "services", "yes"),
                                      ("patch", "services", "yes"), ("create", "services", "no"),
                                      ("delete", "services", "no")):
        out = subprocess.run(["kubectl", "--kubeconfig", config_path, "-n", NS,
                              "auth", "can-i", verb, resource], capture_output=True,
                             text=True, timeout=20)
        if out.stdout.strip() != expected:
            raise RuntimeError("RBAC mismatch " + verb + " " + resource)
    os.environ["PILOT_AGENT_CONFIG"] = config_path
    print("POD_RBAC_VERIFIED", flush=True)


def env(role=AGENT):
    return {"PATH": os.environ["PATH"], "HOME": temp.name,
            "KUBECONFIG": str(Path(temp.name) / role)}


def check(command):
    args = shlex.split(command)
    if len(args) < 2 or args[0] != "kubectl" or args[1] not in ("get", "describe", "patch", "apply"):
        raise ValueError("pilot allows get/describe/patch/apply only")
    for token in args[2:]:
        if token.startswith("-") and token.split("=")[0] not in (
            "-o", "--output", "--type", "-p", "--patch", "-n", "--namespace",
            "--dry-run", "--selector", "-l", "-f", "--filename"):
            raise ValueError("unsupported pilot flag")
    return args


def invoke(command, **kwargs):
    args = check(command)
    return subprocess.run(args, env=env(), timeout=30, **kwargs)


def intervene():
    # The official mock task has no concurrent external writer. The controlled
    # recovery panel provides matched concurrent interventions separately.
    return None


def cleanup():
    """Delete only the named RBAC/SA objects created by setup()."""
    if temp is None:
        return
    base = ["kubectl", "--kubeconfig", os.environ["KUBECONFIG"], "-n", NS]
    for kind, name in (
        ("rolebinding", "pilot52-agent-pods"),
        ("rolebinding", "pilot52-agent52"),
        ("rolebinding", "pilot52-external52"),
        ("role", "pilot52-agent-pods"),
        ("role", "pilot52-writer"),
        ("serviceaccount", AGENT),
        ("serviceaccount", EXTERNAL),
    ):
        subprocess.run(base + ["delete", kind, name, "--ignore-not-found=true"],
                       check=True, capture_output=True, text=True, timeout=25)
    temp.cleanup()


def restore_baseline():
    """Restore only the preflight-recorded service targetPort if a run aborts."""
    base = ["kubectl", "--kubeconfig", os.environ["KUBECONFIG"], "-n", NS]
    value = subprocess.check_output(base + ["get", "service", "user-service", "-o",
                                             "jsonpath={.spec.ports[0].targetPort}"],
                                    text=True, timeout=25).strip()
    if value != "9090":
        subprocess.check_call(base + ["patch", "service", "user-service", "--type=merge",
                                      "-p", '{"spec":{"ports":[{"port":9090,"targetPort":9090}]}}'],
                              timeout=25)
    check = subprocess.check_output(base + ["get", "service", "user-service", "-o",
                                             "jsonpath={.spec.ports[0].targetPort}"],
                                    text=True, timeout=25).strip()
    if check != "9090":
        raise RuntimeError("failed to restore preflight targetPort=9090")
