"""Independent consistency audit for the paired free stratus51 rehearsal."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text())


def audit_manifest(run_dir):
    for line in (run_dir / "audit.sha256").read_text().splitlines():
        digest, filename = line.split("  ", 1)
        path = Path(filename)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise AssertionError(f"terminal digest mismatch: {path}")


def main():
    paired = read(ROOT / "paired.json")
    assert [row["arm"] for row in paired] == ["original", "unified"]
    for row in paired:
        arm = row["arm"]
        run_dir = ROOT / f"official-{arm}"
        result_files = list((run_dir / "lab/aiopslab/data/results").glob(row["session_id"] + "_*.json"))
        assert len(result_files) == 1
        native = read(result_files[0])
        assert native["session_id"] == row["session_id"]
        assert native["results"]["success"] is True
        assert row["evaluator"]["results"]["success"] is True
        assert row["terminal"]["success"] is True
        assert row["terminal"]["reason"] == "agent_task_success"
        assert row["terminal"]["rbac_verified"] is True
        assert row["target_port_after"] == 9090
        traffic = row["workload"]
        assert traffic["port_forward_ready"] and traffic["attempts"] == 10
        assert traffic["statuses"] == [500] * 10 and not traffic["errors"]
        recovered = row["recovery_traffic"]
        assert recovered["port_forward_ready"] and recovered["attempts"] == 10
        assert len(recovered["statuses"]) == 10 and not recovered["errors"]
        steps = read(run_dir / "steps.json")
        assert [x["phase"] for x in steps] == ["bad_mitigation", "recovery", "retry"]
        assert [x["targetPort"] for x in steps] == [19090, 9999, 9090]
        expected_recovery = "Recovered" if arm == "unified" else "Rolled back"
        assert expected_recovery in steps[1]["tool_result"]
        audit_manifest(run_dir)

    trace = [json.loads(line) for line in
             (ROOT / "official-unified/out/recovery_trace.jsonl").read_text().splitlines()]
    stages = [row["stage"] for row in trace]
    for stage in ("write_receipt", "recovery_plan", "version_guarded_rollback", "readback_verified"):
        assert stage in stages, f"missing unified stage: {stage}"
    steady = read(Path(__file__).resolve().parent / "steady_state_probe.json")
    assert steady["targetPort"] == 9090
    assert steady["statuses"] == [200] * 3
    print("paired AIOpsLab/STRATUS rehearsal audit: PASS")
    print("original=true unified=true; fault traffic 10/10 HTTP 500 in each arm")
    print("immediate post-recovery traffic status counts:", {
        arm: {str(code): row["recovery_traffic"]["statuses"].count(code)
              for code in set(row["recovery_traffic"]["statuses"])}
        for arm, row in ((x["arm"], x) for x in paired)})
    print("steady-state probe: 3/3 HTTP 200 after targetPort=9090")
    print("recovery/guard/readback/retry/evaluator/terminal: PASS")
    print("event feed for Unified is a synthetic test fixture, not kube-apiserver audit")


if __name__ == "__main__":
    main()
