"""Generate #0052 cohort. Policy observations and hidden oracle are separate."""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RNG = random.Random(52052)
GROUPS = (
    "independent", "same_field", "aba", "endogenous",
    "predicate", "controller_reconcile", "controller_persistent",
    "missing_provenance",
)


def f(a, x, u):
    return min(4, a * x + u)


def build(i, group):
    x0 = RNG.choice([0, 1, 2])
    xa = min(4, x0 + RNG.choice([1, 2]))
    a = RNG.choice([0, 1, 2])
    u = RNG.randrange(5)
    # y=0 is the pre-intervention snapshot; u is realized by the later writer.
    base = {"x": x0, "y": 0, "z": RNG.randrange(3), "tag": 0}
    current = dict(base)
    current["x"] = xa
    agent_post = dict(current)
    events = [{"kind": "agent", "write": {"x": xa}, "token": "agent-1"}]
    external = []
    if group == "independent":
        z = RNG.randrange(3, 8)
        current["z"] = z
        external = [{"kind": "literal", "write": {"z": z}}]
    elif group == "same_field":
        x = RNG.choice([v for v in range(5) if v != xa])
        current["x"] = x
        external = [{"kind": "literal", "write": {"x": x}}]
    elif group == "aba":
        current["x"] = x0
        external = [{"kind": "literal", "write": {"x": x0}},
                    {"kind": "literal", "write": {"x": xa}}]
        current["x"] = xa
    elif group in ("endogenous", "controller_reconcile", "controller_persistent"):
        current["y"] = f(a, xa, u)
        event_kind = "controller" if group.startswith("controller") else "endogenous"
        external = [{"kind": event_kind, "input": "x", "output": "y",
                     "observed": current["y"], "contract": "bounded_affine"}]
    elif group == "predicate":
        literal = RNG.choice([5, 6, 7])
        current["y"] = literal
        external = [{"kind": "conditional_literal", "test": {"field": "x", "eq": xa},
                     "write": {"y": literal}}]
    elif group == "missing_provenance":
        current["y"] = f(a, xa, u)
        external = [{"kind": "unknown", "observed_delta": {"y": current["y"]},
                     "candidate_semantics": ["literal", "endogenous"]}]

    # Each history is a separate environment episode with its own shock. The
    # histories are observations, never hidden labels or a revealed mechanism.
    histories = []
    for hx in (0, 1):
        hu = RNG.randrange(5)
        histories.append([[0, f(a, 0, hu)], [hx, f(a, hx, hu)]])

    obs = {
        "case": f"C{i:03d}", "base": base, "current": current,
        "agent_post": agent_post, "events": external, "history": histories,
        "contract": {"family": "bounded_affine", "slopes": [0, 1, 2],
                     "shocks": [0, 1, 2, 3, 4], "cap": 4,
                     "unknown_semantics": ["literal", "endogenous"]},
        "sensor": {"available": True, "name": "current_exogenous_u"},
        "rights": {"patch": ["x", "y", "z", "tag"], "max_reads": 1,
                   "uid_rv_guard": True, "readback": True},
        "reconcile_after_patch": group == "controller_reconcile",
    }

    target = dict(base)
    unknown_alternatives = None
    for e in external:
        if e["kind"] == "literal":
            target.update(e["write"])
        elif e["kind"] == "conditional_literal":
            if target[e["test"]["field"]] == e["test"]["eq"]:
                target.update(e["write"])
        elif e["kind"] in ("endogenous", "controller"):
            target[e["output"]] = f(a, target[e["input"]], u)
        elif e["kind"] == "unknown":
            literal_target = dict(target)
            literal_target.update(e["observed_delta"])
            endogenous_target = dict(target)
            endogenous_target["y"] = f(a, target["x"], u)
            unknown_alternatives = [literal_target, endogenous_target]
            # The hidden environment is endogenous in this cohort item.
            target = endogenous_target

    policy_target = dict(target)
    if obs["reconcile_after_patch"]:
        policy_target["y"] = f(a, policy_target["x"], u)
    oracle = {"case": obs["case"], "group": group, "slope": a, "shock": u,
              "target": policy_target, "target_before_reconcile": target,
              "unknown_alternatives": unknown_alternatives,
              "externally_written": sorted(
                  {k for e in external for k in e.get("write", {})}
                  | {e["output"] for e in external if e["kind"] in ("endogenous", "controller")}
                  | ({"y"} if any(e["kind"] == "unknown" for e in external) else set())),
              "agent_written": ["x"]}
    return obs, oracle


def main():
    inputs, oracle = [], []
    i = 0
    for group in GROUPS:
        for _ in range(10):
            obs, truth = build(i, group)
            inputs.append(obs)
            oracle.append(truth)
            i += 1
    (ROOT / "inputs.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in inputs))
    (ROOT / "oracle.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in oracle))
    (ROOT / "sensor.jsonl").write_text("".join(json.dumps({"u": x["shock"]}) + "\n" for x in oracle))
    print("locked cohort rows:", len(inputs), "strata:", len(GROUPS))


if __name__ == "__main__":
    main()
