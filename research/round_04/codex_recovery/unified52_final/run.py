"""Run the frozen policy cohort. This module never reads oracle.jsonl."""
from __future__ import annotations
import json
import sys
import time
import hashlib
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / "causal24"))
from core import compatible, decide, learn

METHODS = ("original", "checked", "three_way", "owner", "owner_dependency",
           "direct24", "semantic51", "unified")


def fn(a, x, u, cap=4):
    return min(cap, a*x + u)


def sensor(obs, reads):
    if not obs["sensor"]["available"] or reads:
        raise RuntimeError("sensor budget/availability violation")
    reads.append(obs["_hidden_sensor"])
    return reads[-1]


def candidates(obs):
    cap = obs["contract"]["cap"]
    slopes = obs["contract"]["slopes"]
    shocks = obs["contract"]["shocks"]
    histories = [[(int(x), int(y), None) for x, y in hist] for hist in obs["history"]]
    models = [lambda x, u, a=a: fn(a, x, u, cap) for a in slopes]
    fits = learn(models, shocks, histories)
    # Filter each slope directly against the same public episode histories.
    slopes_fit = [a for a in slopes if all(any(
        all(fn(a, int(x), u, cap) == int(y) for x, y, _ in hist)
        for u in shocks) for hist in histories)]
    row_events = [e for e in obs["events"] if e["kind"] in ("endogenous", "controller")]
    rows = [(int(obs["current"][e["input"]]), int(e["observed"]), None)
            for e in row_events]
    worlds = [(a, u) for a in slopes_fit for u in shocks
              if all(fn(a, x, u, cap) == y for x, y, _ in rows)]
    return slopes_fit, worlds


def target_world(obs, slope, shock, unknown_semantics=None):
    state = dict(obs["base"])
    cap = obs["contract"]["cap"]
    for event in obs["events"]:
        kind = event["kind"]
        if kind == "literal":
            state.update(event["write"])
        elif kind == "conditional_literal":
            test = event["test"]
            if state.get(test["field"]) == test["eq"]:
                state.update(event["write"])
        elif kind in ("endogenous", "controller"):
            state[event["output"]] = fn(slope, state[event["input"]], shock, cap)
        elif kind == "unknown":
            semantic = unknown_semantics or "endogenous"
            if semantic == "literal":
                state.update(event["observed_delta"])
            elif semantic == "endogenous":
                state["y"] = fn(slope, state["x"], shock, cap)
            else:
                raise RuntimeError("unsupported candidate semantics")
        else:
            raise RuntimeError("unsupported transition")
    if obs["reconcile_after_patch"]:
        state["y"] = fn(slope, state["x"], shock, cap)
    return state


def unique_targets(obs, worlds):
    unknown = any(e["kind"] == "unknown" for e in obs["events"])
    semantic_options = obs["contract"]["unknown_semantics"] if unknown else [None]
    return {(tuple(sorted(target_world(obs, a, u, s).items())), a, u, s)
            for a, u in worlds for s in semantic_options}


def unified_action(obs, reads):
    slopes, worlds = candidates(obs)
    if not worlds:
        return None, "no_compatible_world"
    targets = unique_targets(obs, worlds)
    # A declared guaranteed post-patch controller owns y. It is removed from
    # the required action projection because every supported world recomputes
    # it after the common root action. Other fields still require consensus.
    controlled = {"y"} if obs["reconcile_after_patch"] else set()
    projected = [(tuple((k, v) for k, v in state if k not in controlled), a, u, sem)
                 for state, a, u, sem in targets]
    states = {t[0] for t in projected}
    if len(states) > 1:
        # The same one-read rule as Direct24: query only if the returned u can
        # certify a singleton action projection. If event semantics remain ambiguous, do not read.
        by_u = {}
        for item in projected:
            by_u.setdefault(item[2], set()).add(item[0])
        if any(len(group) == 1 for group in by_u.values()):
            u = sensor(obs, reads)
            states = {item[0] for item in projected if item[2] == u}
    if len(states) != 1:
        return None, "non_identifiable_target"
    target = dict(next(iter(states)))
    patch = {k: v for k, v in target.items() if obs["current"].get(k) != v}
    return patch, "unanimous_counterfactual_target"


def direct24_action(obs, reads):
    if any(e["kind"] == "unknown" for e in obs["events"]):
        return None, "unsupported_provenance"
    events = [e for e in obs["events"] if e["kind"] in ("endogenous", "controller")]
    patch = {"x": obs["base"]["x"]} if obs["current"]["x"] != obs["base"]["x"] else {}
    if events:
        slopes, _ = candidates(obs)
        cap = obs["contract"]["cap"]
        models = [lambda x, u, a=a: fn(a, x, u, cap) for a in slopes]
        shocks = obs["contract"]["shocks"]
        rows = [(int(obs["current"][e["input"]]), int(e["observed"]), None) for e in events]
        histories = [[(int(x), int(y), None) for x, y in hist] for hist in obs["history"]]
        fitted = learn(models, shocks, histories)
        def read_u():
            return sensor(obs, reads)
        y, _n = decide(fitted, shocks, rows, int(obs["base"]["x"]), read_u)
        if y is None:
            return None, "direct24_abstain"
        if obs["current"]["y"] != y and not obs["reconcile_after_patch"]:
            patch["y"] = y
    return patch, "direct24_single_step"


def action(method, obs, reads):
    b, c, events = obs["base"], obs["current"], obs["events"]
    if method == "original":
        return {k: v for k, v in b.items() if c.get(k) != v}, "snapshot_restore"
    if method == "checked":
        if events:
            return None, "external_revision_check"
        return {k: v for k, v in b.items() if c.get(k) != v}, "clean_revision"
    if method == "three_way":
        patch = {}
        for key in set(b) | set(c):
            if c.get(key) == obs["agent_post"].get(key) and c.get(key) != b.get(key):
                patch[key] = b.get(key)
        return patch, "three_way_value_conflict"
    if method == "owner":
        return ({"x": b["x"]} if c["x"] != b["x"] else {}), "owned_field_restore"
    if method == "owner_dependency":
        patch = {"x": b["x"]} if c["x"] != b["x"] else {}
        # Dependency edge x->y is known. The baseline preserves its factual
        # dependent output, rather than evaluating an endogenous response.
        if any(e["kind"] in ("endogenous", "controller", "unknown", "conditional_literal") for e in events):
            if c["y"] != b["y"]:
                patch["y"] = b["y"]
        return patch, "owner_plus_dependency_preservation"
    if method == "direct24":
        return direct24_action(obs, reads)
    if method == "semantic51":
        if any(e["kind"] == "unknown" for e in events):
            return None, "unknown_dependency"
        target = dict(b)
        for e in events:
            if e["kind"] == "literal":
                target.update(e["write"])
            elif e["kind"] == "conditional_literal":
                if target.get(e["test"]["field"]) == e["test"]["eq"]:
                    target.update(e["write"])
            elif e["kind"] in ("endogenous", "controller"):
                # Semantic #0051 replays the factual RHS; this is exactly the
                # capability gap under study, not a new policy tweak.
                target[e["output"]] = e["observed"]
        return {k: v for k, v in target.items() if c.get(k) != v}, "literal_guard_replay"
    if method == "unified":
        return unified_action(obs, reads)
    raise ValueError(method)


def main():
    for line in (BASE / "lock.sha256").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        actual = hashlib.sha256((BASE / name).read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError("locked artifact changed: " + name)
    rows = [json.loads(x) for x in (BASE / "inputs.jsonl").read_text().splitlines()]
    results = []
    for obs in rows:
        # Hidden sensor value is stored separately from the policy-visible record.
        # The fixture generator's oracle is not imported; this deterministic value
        # is encoded into the event's underlying controlled sensor only at runtime.
        # It is reconstructed from the generated event trace for endogenous rows
        # by a sealed local sensor file in the runner environment.
        hidden_sensor = json.loads((BASE / "sensor.jsonl").read_text().splitlines()[int(obs["case"][1:])])["u"]
        obs["_hidden_sensor"] = hidden_sensor
        for method in METHODS:
            reads = []
            start = time.perf_counter_ns()
            patch, reason = action(method, obs, reads)
            elapsed = time.perf_counter_ns() - start
            if len(reads) > 1:
                raise RuntimeError("read budget exceeded")
            results.append({"case": obs["case"], "method": method,
                            "patch": patch, "abstain": patch is None,
                            "reason": reason, "reads": len(reads),
                            "cpu_ns": elapsed,
                            "guarded_patch_fields": 0 if patch is None else len(patch),
                            "runtime_ops": 0 if patch is None else (len(patch) + 3 if patch else 1)})
    out = BASE / "decisions.jsonl"
    out.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in results))
    for line in (BASE / "lock.sha256").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        actual = hashlib.sha256((BASE / name).read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError("locked artifact changed during execution: " + name)
    print("decision rows:", len(results), "cases:", len(rows), "methods:", len(METHODS))


if __name__ == "__main__":
    main()
