"""Independent scorer and protocol auditor; it imports no policy functions."""
import hashlib
import json
import statistics
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
METHODS = ("original", "checked", "three_way", "owner", "owner_dependency",
           "direct24", "semantic51", "unified")


def rows(name):
    return [json.loads(x) for x in (BASE / name).read_text().splitlines() if x]


def verify_lock():
    for line in (BASE / "lock.sha256").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        actual = hashlib.sha256((BASE / name).read_bytes()).hexdigest()
        if expected != actual:
            raise AssertionError("locked artifact changed: " + name)


def main():
    verify_lock()
    inputs, oracle, decisions = (rows("inputs.jsonl"), rows("oracle.jsonl"),
                                 rows("decisions.jsonl"))
    assert len(inputs) == len(oracle) == 80
    assert len(decisions) == 80 * len(METHODS)
    obs = {x["case"]: x for x in inputs}
    truth = {x["case"]: x for x in oracle}
    by_method = defaultdict(list)
    expected_pairs = {(x["case"], m) for x in inputs for m in METHODS}
    assert {(x["case"], x["method"]) for x in decisions} == expected_pairs
    assert len({(x["case"], x["method"]) for x in decisions}) == len(decisions)
    for d in decisions:
        o, t = obs[d["case"]], truth[d["case"]]
        assert d["reads"] <= o["rights"]["max_reads"]
        if d["abstain"]:
            assert d["patch"] is None
            final = dict(o["current"])
        else:
            assert set(d["patch"] or {}) <= set(o["rights"]["patch"])
            final = dict(o["current"])
            final.update(d["patch"] or {})
            if o["reconcile_after_patch"]:
                final["y"] = min(4, t["slope"] * final["x"] + t["shock"])
        target = t["target"]
        harm = sum(o["current"].get(k) == target.get(k)
                   and final.get(k) != target.get(k) for k in set(target) | set(final))
        external = t["externally_written"]
        preserved = sum(final.get(k) == target.get(k) for k in external)
        row = {"case": d["case"], "group": t["group"], "method": d["method"],
               "exact": int(final == target), "harm": int(harm),
               "preserved": preserved, "preservation_den": len(external),
               "coverage": int(not d["abstain"]), "abstain": int(d["abstain"]),
               "reads": d["reads"], "guarded_patch_fields": d["guarded_patch_fields"],
               "runtime_ops": d["runtime_ops"], "cpu_ns": d["cpu_ns"]}
        by_method[d["method"]].append(row)

    print("cases=80 methods=8 cells=640 locked=PASS")
    print("method exact/80 harm coverage abstain preservation reads patch_fields runtime_ops median_cpu_us")
    for method in METHODS:
        rs = by_method[method]
        den = sum(x["preservation_den"] for x in rs)
        print(method,
              sum(x["exact"] for x in rs),
              sum(x["harm"] for x in rs),
              sum(x["coverage"] for x in rs),
              sum(x["abstain"] for x in rs),
              f"{sum(x['preserved'] for x in rs)}/{den}",
              sum(x["reads"] for x in rs),
              sum(x["guarded_patch_fields"] for x in rs),
              sum(x["runtime_ops"] for x in rs),
              round(statistics.median(x["cpu_ns"] for x in rs) / 1000, 3))
    print("\nby stratum exact/10 harm coverage reads median_cpu_us")
    groups = sorted({x["group"] for x in truth.values()})
    for group in groups:
        for method in METHODS:
            rs = [x for x in by_method[method] if x["group"] == group]
            print(group, method, sum(x["exact"] for x in rs), sum(x["harm"] for x in rs),
                  sum(x["coverage"] for x in rs), sum(x["reads"] for x in rs),
                  round(statistics.median(x["cpu_ns"] for x in rs) / 1000, 3))

    # Paired algorithmic checks and retained negative-result accounting.
    for left, right, group in (("unified", "direct24", "endogenous"),
                               ("unified", "semantic51", "endogenous"),
                               ("unified", "owner", "aba"),
                               ("unified", "semantic51", "missing_provenance")):
        a = {x["case"]: x for x in by_method[left] if x["group"] == group}
        b = {x["case"]: x for x in by_method[right] if x["group"] == group}
        print("paired", left, right, group,
              "exact_delta", sum(a[k]["exact"] - b[k]["exact"] for k in a),
              "harm", sum(x["harm"] for x in a.values()), sum(x["harm"] for x in b.values()))

    # Machine-readable compact table for paper/report use.
    compact = {m: {"exact": sum(x["exact"] for x in by_method[m]),
                   "harm": sum(x["harm"] for x in by_method[m]),
                   "coverage": sum(x["coverage"] for x in by_method[m]),
                   "abstain": sum(x["abstain"] for x in by_method[m]),
                   "reads": sum(x["reads"] for x in by_method[m]),
                   "guarded_patch_fields": sum(x["guarded_patch_fields"] for x in by_method[m]),
                   "runtime_ops": sum(x["runtime_ops"] for x in by_method[m]),
                   "median_cpu_us": statistics.median(x["cpu_ns"] for x in by_method[m]) / 1000}
               for m in METHODS}
    (BASE / "summary.json").write_text(json.dumps(compact, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
