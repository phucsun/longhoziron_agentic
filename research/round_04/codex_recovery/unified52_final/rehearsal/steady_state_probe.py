"""Bounded post-rehearsal HTTP readback on the preserved SocialNetwork app."""
import json
import os
import subprocess
import time
from pathlib import Path

import requests

NS = "socialnetwork"
KUBECONFIG = os.environ["KUBECONFIG"]
HERE = Path(__file__).resolve().parent


def main():
    target = subprocess.check_output(
        ["kubectl", "--kubeconfig", KUBECONFIG, "-n", NS, "get", "service", "user-service",
         "-o", "jsonpath={.spec.ports[0].targetPort}"], text=True, timeout=20).strip()
    if target != "9090":
        raise RuntimeError(f"post-rehearsal targetPort is {target}, expected 9090")
    proc = subprocess.Popen(
        ["kubectl", "--kubeconfig", KUBECONFIG, "-n", NS, "port-forward",
         "service/nginx-thrift", "18083:8080"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True)
    client = requests.Session()
    client.trust_env = False
    result = {"targetPort": int(target), "statuses": [], "bodies": [], "errors": []}
    try:
        for _ in range(50):
            try:
                client.get("http://127.0.0.1:18083/", timeout=1)
                break
            except requests.RequestException:
                if proc.poll() is not None:
                    raise RuntimeError("port-forward exited before ready")
                time.sleep(.2)
        for i in range(3):
            try:
                response = client.post(
                    "http://127.0.0.1:18083/wrk2-api/post/compose",
                    data={"username": "username_1", "user_id": "1", "text": f"stratus52 steady {i}",
                          "media_ids": "", "media_types": "", "post_type": "0"},
                    timeout=5)
                result["statuses"].append(response.status_code)
                result["bodies"].append(response.text[:120])
            except requests.RequestException as exc:
                result["errors"].append(type(exc).__name__)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
    (HERE / "steady_state_probe.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    if result["statuses"] != [200] * 3 or result["errors"]:
        raise RuntimeError("steady-state traffic probe failed")


if __name__ == "__main__":
    main()
