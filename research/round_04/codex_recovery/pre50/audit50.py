"""Read-only audit of saved #0050 outputs. Does not start or mutate a cluster."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / ".pilot50"
METHODS = ["original", "checked", "three", "owner", "field", "semantic"]
AREAS = {
    "cohort": ["agent", "independent", "same", "aba", "controller"],
    "diagnostic": ["dependent"],
    "remaining": ["race", "missing"],
}


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def spec(obj):
    return obj["spec"]


def diff_paths(a, b, path=()):
    """Structural leaf differences, independent of the experiment scorer."""
    if a == b:
        return []
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for key in sorted(set(a) | set(b)):
            child = path + (key,)
            if key not in a or key not in b:
                out.append(child)
            else:
                out.extend(diff_paths(a[key], b[key], child))
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out.extend(diff_paths(x, y, path + (str(i),)))
        return out
    return [path]


def overlaps(a, b):
    n = min(len(a), len(b))
    return a[:n] == b[:n]


def check_freeze(path: Path):
    errors = []
    for line in path.read_text().splitlines():
        expected, rel = line.split(maxsplit=1)
        target = ROOT / rel
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            errors.append(f"hash mismatch: {rel}")
    return errors


def main():
    errors = []
    all_rows = []
    by_case = defaultdict(dict)
    feed_path = DATA / "feed"
    feed = [json.loads(line) for line in feed_path.read_text().splitlines() if line.strip()]
    for area, cases in AREAS.items():
        rows = read_jsonl(DATA / area / "raw.jsonl")
        expected_cases = []
        for case in cases:
            order = METHODS.copy()
            random.Random("50" + case).shuffle(order)
            expected_cases.extend((case, method) for method in order)
        observed = [(r["case"], r["method"]) for r in rows]
        if observed != expected_cases:
            errors.append(f"{area}: cell count/order differs from the frozen schedule")
        all_rows.extend(rows)
        for row in rows:
            key = (row["case"], row["method"])
            if key in by_case:
                errors.append(f"duplicate cell: {key}")
            by_case[key] = row
            cell_dir = DATA / area / f"{row['case']}-{row['method']}"
            evidence = json.loads((cell_dir / "evidence.json").read_text())
            twin = json.loads((cell_dir / "twin.json").read_text())
            b, pre, post = evidence["base"], evidence["pre"], evidence["post"]
            base_spec, pre_spec, post_spec, twin_spec = map(spec, (b, pre, post, twin))

            same_uid = b["metadata"]["uid"] == post["metadata"]["uid"]
            if not same_uid or not row["same_uid"]:
                errors.append(f"{key}: factual UID changed")
            correct = post_spec == twin_spec
            needed = pre_spec != twin_spec
            changed = pre_spec != post_spec
            before = diff_paths(pre_spec, twin_spec)
            after = diff_paths(post_spec, twin_spec)
            harm = any(not any(overlaps(p, q) for q in before) for p in after)
            protected = diff_paths(base_spec, twin_spec)
            preserved = None if not protected else not any(
                overlaps(p, q) for p in protected for q in after
            )
            if (row["correct"] != correct or row["needed"] != needed
                    or row["changed"] != changed or row["harm"] != harm
                    or row["protected"] != preserved):
                errors.append(f"{key}: saved score disagrees with raw spec recomputation")
            if row["abstained"] != bool(row.get("reason")):
                errors.append(f"{key}: refusal flag disagrees with reason")

            stored = evidence["events"]
            name = evidence["base"]["metadata"]["name"]
            raw = [e for e in feed
                   if e.get("stage") == "ResponseComplete"
                   and e.get("objectRef", {}).get("resource") == "deployments"
                   and e.get("objectRef", {}).get("name") == name
                   and e.get("objectRef", {}).get("namespace") == "lab50"
                   and e.get("verb") in ("patch", "update")]
            initial = next((i for i, e in enumerate(raw)
                            if e.get("user", {}).get("username") == "agent"
                            and e.get("verb") == "patch"
                            and not any(op.get("path") == "/metadata/uid"
                                        for op in (e.get("requestObject") or [])
                                        if isinstance(op, dict))), None)
            if initial is None or raw[initial:initial + len(stored)] != stored:
                errors.append(f"{key}: saved event suffix differs from full audit feed")
            elif any(e.get("objectRef", {}).get("subresource") != "status"
                     for e in raw[initial + len(stored):]):
                errors.append(f"{key}: post-snapshot audit tail contains a non-status write")
            ids = [e.get("auditID") for e in stored]
            if len(ids) != len(set(ids)):
                errors.append(f"{key}: duplicate audit ID")
            if any(e.get("stage") != "ResponseComplete" for e in stored):
                errors.append(f"{key}: incomplete audit stage")

    if len(all_rows) != 48 or len(by_case) != 48:
        errors.append(f"expected 48 valid scored cells, found {len(all_rows)}")
    names = [r["name"] for r in all_rows]
    if len(names) != len(set(names)):
        errors.append("resource names were reused across scored cells")
    uids = []
    for area, cases in AREAS.items():
        for case in cases:
            for method in METHODS:
                cell = DATA / area / f"{case}-{method}"
                uids.append(json.loads((cell / "evidence.json").read_text())["base"]["metadata"]["uid"])
    if len(uids) != len(set(uids)):
        errors.append("resource UIDs were reused across scored cells")

    semantic_missing = by_case[("missing", "semantic")]
    if not semantic_missing["abstained"] or "unknown provenance" not in semantic_missing["reason"]:
        errors.append("Semantic did not abstain on missing provenance")
    semantic_race = by_case[("race", "semantic")]
    race_events = json.loads((DATA / "remaining" / "race-semantic" / "evidence.json").read_text())["events"]
    recovery_codes = [e["responseStatus"]["code"] for e in race_events
                      if e.get("user", {}).get("username") == "agent"
                      and e.get("verb") == "patch"
                      and any(op.get("path") == "/metadata/uid"
                              for op in (e.get("requestObject") or [])
                              if isinstance(op, dict))]
    if recovery_codes != [422, 200] or not semantic_race["correct"]:
        errors.append("Semantic race did not reject stale commit then recover")

    state_rows = [json.loads(line) for line in
                  (DATA / "svc4" / "states.jsonl").read_text().splitlines() if line.strip()]
    expected_labels = ["wrong", "external", "rollback", "retry"]
    expected_ports = [19090, 19090, 9999, 9090]
    if [x[0] for x in state_rows] != expected_labels:
        errors.append("service rehearsal state sequence is incomplete")
    if [x[1]["spec"]["ports"][0]["targetPort"] for x in state_rows] != expected_ports:
        errors.append("service rehearsal port transitions do not match expected values")
    service_uids = [x[1]["metadata"]["uid"] for x in state_rows]
    if len(set(service_uids)) != 1:
        errors.append("service UID changed during rollback/retry rehearsal")
    for label, obj in state_rows[1:]:
        if obj["spec"]["selector"].get("extra") != "keep":
            errors.append(f"service rehearsal lost external selector field at {label}")
    service_trace = read_jsonl(DATA / "svc4" / "recovery_trace.jsonl")
    if not any(x.get("stage") == "readback_verified" for x in service_trace):
        errors.append("service rehearsal has no readback-verified trace event")
    if not any("Recovered Service/" in line for line in (DATA / "svc4.log").read_text().splitlines()):
        errors.append("service rehearsal log has no recovery completion")
    if not any(isinstance(x.get("ops"), list) and any(
            op.get("path") == "/metadata/resourceVersion" for op in x["ops"])
            for x in service_trace):
        errors.append("service rehearsal recovery lacks a resourceVersion guard")

    errors.extend(check_freeze(ROOT / "research/round_04/codex_recovery/pre50/freeze.sha256"))
    errors.extend(check_freeze(ROOT / "research/round_04/codex_recovery/pre50/addendum.sha256"))

    print("scored cells:", len(all_rows), "(one per case/method)")
    print("service rehearsal:", "4 state checkpoints, UID stable, external field preserved")
    print("freeze and addendum hashes:", "verified" if not errors else "see errors")
    for method in METHODS:
        rows = [r for r in all_rows if r["method"] == method]
        print(
            method,
            "correct", sum(bool(r["correct"]) for r in rows), "/", len(rows),
            "coverage", sum(not r["abstained"] for r in rows), "/", len(rows),
            "harm", sum(bool(r["harm"]) for r in rows),
            "unnecessary_refusal", sum(bool(r["abstained"] and r["needed"] and r["case"] != "missing") for r in rows),
            "median_ms", round(statistics.median(r["ms"] for r in rows), 3),
            "logical_calls", sum(len(r.get("calls", [])) for r in rows),
        )
    if errors:
        for error in errors:
            print("FAIL:", error)
        raise SystemExit(1)
    print("independent raw-spec, event-feed, UID, refusal, race and rehearsal checks: PASS")


if __name__ == "__main__":
    main()
