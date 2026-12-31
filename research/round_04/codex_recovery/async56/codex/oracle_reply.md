```python
from bisect import bisect_right
from itertools import product

D = 5
QUIET = {"affine": 0, "step": 0, "sum": 1, "match": 0, "max": 0}


def clip(value):
    return max(0, min(D - 1, value))


FAM = {
    "affine": lambda t, x, u: clip(min(t[1], t[0] * x[0] + u)),
    "step": lambda t, x, u: clip(
        (t[1] if x[0] >= t[0] else t[2]) + (u if t[3] else 0)
    ),
    "sum": lambda t, x, u: clip(t[0] * x[0] + t[1] * x[1] + t[2] + (u - 1)),
    "match": lambda t, x, u: clip(
        t[0] if (x[0] == x[1]) == bool(t[2]) else t[1] + u
    ),
    "max": lambda t, x, u: clip(
        max(x[0] - t[0], x[1] - t[1]) + (u if t[2] else 0)
    ),
}


def oracle(I, robust=True, cap=2_000_000):
    """Enumerate worlds allowed by SPEC_ORACLE.md; robust has no separate semantics there."""
    del robust

    if cap < 0:
        raise ValueError("cap must be nonnegative")

    examined = 0

    def charge():
        nonlocal examined
        examined += 1
        if examined > cap:
            raise OverflowError("oracle search exceeded cap")

    src0 = I["src0"]
    nsrc = I["nsrc"]
    delta = I["delta"]
    Lam = I["Lam"]
    kinds = I["kinds"]
    theta_candidates = I["thetas"]

    def source_index(var):
        return int(var[1:])

    def make_source_history(keep_event):
        histories = {}
        for i in range(nsrc):
            var = f"s{i}"
            events = [
                event
                for event in I["log"]
                if event["var"] == var and keep_event(event)
            ]
            events.sort(key=lambda event: event["slot"])
            histories[var] = (
                [event["slot"] for event in events],
                [event["value"] for event in events],
            )
        return histories

    factual_sources = make_source_history(lambda event: True)
    counterfactual_sources = make_source_history(
        lambda event: event["who"] != "agent"
    )

    def source_value(histories, var, p):
        times, values = histories[var]
        index = bisect_right(times, p) - 1
        if index < 0:
            return src0[source_index(var)]
        return values[index]

    latches = sorted(I["latches"], key=lambda latch: (latch["slot"], latch["var"]))
    levels = {level["var"]: level for level in I["levels"]}
    latches_by_var = {latch["var"]: latch for latch in latches}
    latch_index = {latch["var"]: i for i, latch in enumerate(latches)}

    level_writes = {}
    for var, level in levels.items():
        writes = sorted(level["writes"], key=lambda write: write["slot"])
        level_writes[var] = (
            [write["slot"] for write in writes],
            [write["value"] for write in writes],
        )

    def level_factual_value(var, p):
        level = levels[var]
        times, values = level_writes[var]
        index = bisect_right(times, p) - 1
        if index < 0:
            return level["init"]
        return values[index]

    def mechanism_value(mech, theta, inputs):
        kind = kinds[mech]
        return FAM[kind](theta, tuple(inputs), QUIET[kind])

    def read_window(slot):
        return range(slot - 1 - delta, slot)

    def source_inputs(reads, positions, histories):
        return tuple(
            source_value(histories, var, p)
            for var, p in zip(reads, positions)
        )

    def levels_match(theta_vector):
        for level in I["levels"]:
            mech = level["mech"]
            theta = theta_vector[mech]
            reads = level["reads"]

            init_value = mechanism_value(
                mech, theta, tuple(src0[source_index(var)] for var in reads)
            )
            if init_value != level["init"]:
                return False

            for write in level["writes"]:
                found = False
                windows = [read_window(write["slot"]) for _ in reads]
                for positions in product(*windows):
                    charge()
                    inputs = source_inputs(reads, positions, factual_sources)
                    if mechanism_value(mech, theta, inputs) == write["value"]:
                        found = True
                        break
                if not found:
                    return False

        return True

    def factual_read(var, p):
        if var.startswith("s"):
            return source_value(factual_sources, var, p)
        if var.startswith("l"):
            latch = latches_by_var[var]
            return latch["y"] if latch["slot"] <= p else 0
        if var.startswith("v"):
            return level_factual_value(var, p)
        raise ValueError(f"unknown variable: {var}")

    def counterfactual_level_options(var, p, theta_vector, cache):
        key = (var, p)
        if key in cache:
            return cache[key]

        level = levels[var]
        mech = level["mech"]
        theta = theta_vector[mech]
        reads = level["reads"]
        q_window = range(p - Lam - delta, p + 1)
        options = set()

        for positions in product(*(q_window for _ in reads)):
            charge()
            inputs = source_inputs(reads, positions, counterfactual_sources)
            options.add(mechanism_value(mech, theta, inputs))

        result = tuple(sorted(options))
        cache[key] = result
        return result

    possible_values = {latch["var"]: set() for latch in latches}
    any_world = False

    for theta_vector in product(*theta_candidates):
        charge()
        if not levels_match(theta_vector):
            continue

        states = {()}
        level_cache = {}

        for latch in latches:
            mech = latch["mech"]
            theta = theta_vector[mech]
            reads = latch["reads"]
            next_states = set()
            windows = [read_window(latch["slot"]) for _ in reads]

            for state in states:
                for positions in product(*windows):
                    charge()
                    factual_inputs = tuple(
                        factual_read(var, p)
                        for var, p in zip(reads, positions)
                    )
                    if mechanism_value(mech, theta, factual_inputs) != latch["y"]:
                        continue

                    counterfactual_options = []
                    for var, p in zip(reads, positions):
                        if var.startswith("s"):
                            options = (
                                source_value(counterfactual_sources, var, p),
                            )
                        elif var.startswith("l"):
                            earlier = latches_by_var[var]
                            if earlier["slot"] <= p:
                                index = latch_index[var]
                                options = (state[index],)
                            else:
                                options = (0,)
                        elif var.startswith("v"):
                            options = counterfactual_level_options(
                                var, p, theta_vector, level_cache
                            )
                        else:
                            raise ValueError(f"unknown variable: {var}")

                        counterfactual_options.append(options)

                    for cf_inputs in product(*counterfactual_options):
                        charge()
                        value = mechanism_value(mech, theta, cf_inputs)
                        next_states.add(state + (value,))

            states = next_states
            if not states:
                break

        if states:
            any_world = True
            for index, latch in enumerate(latches):
                possible_values[latch["var"]].update(
                    state[index] for state in states
                )

    if not any_world:
        return None

    return {
        var: sorted(values)
        for var, values in possible_values.items()
    }
```
