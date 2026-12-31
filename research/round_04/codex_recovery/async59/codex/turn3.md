Tôi giả định trạng thái được chốt sau mỗi slot; mọi latch dùng cùng vị trí đọc ở factual và phản thực; chỉ write `agent` bị xóa. Để hiện thực gợi ý “đọc cùng biến ở các phiên bản do latch khác ghi”, mã cho phép nhiều latch cùng ghi một biến `target`. SPEC_ORACLE không nói rõ cho phép trường hợp này; nếu bắt buộc mỗi latch có một biến đích riêng, gadget bên dưới cần ngữ nghĩa mở rộng đó.

Gadget dùng một write `ext` quanh mỗi biến để tạo bit assignment qua lựa chọn thời điểm đọc. Mỗi clause dùng hai tầng copy để chọn một trong ba literal: hai literal đầu được ghi vào các phiên bản liên tiếp, latch tầng một chọn một; tầng hai chọn giữa kết quả đó và literal thứ ba. Vì vậy latch clause quan sát được bằng 1 khi và chỉ khi literal được chọn đúng. Hai latch thoát có giá trị phản thực cố định `(0, 1)`.

### BEGIN oracle59c.py
```python
#!/usr/bin/env python3
"""Oracle vét cạn cho log Boolean bất đồng bộ và gadget monotone 3SAT."""

from itertools import product
import random


def apply_fixed(op, args):
    """Các hàm cố định duy nhất: copy một ngõ vào hoặc NOT một ngõ vào."""
    if len(args) != 1:
        raise ValueError(f"{op} cần đúng một ngõ vào")
    x = int(args[0])
    if op == "copy":
        return x
    if op == "not":
        return 1 - x
    raise ValueError(f"toán tử không hỗ trợ: {op}")


def _freeze(state):
    return tuple(sorted(state.items()))


def oracle(instance, query):
    """
    Trả tập giá trị phản thực của một latch nếu query là str.
    Trả tập tuple giá trị nếu query là tuple/list tên latch.

    Oracle duyệt mọi vị trí đọc ở mỗi latch. Các nhánh có cùng trạng thái
    factual/phản thực ở δ+1 slot gần nhất và cùng kết quả query được gộp,
    vì chúng có chính xác cùng các tiếp diễn khả dĩ.
    """
    delta = int(instance["delta"])
    if delta < 0:
        raise ValueError("delta phải không âm")

    scalar_query = isinstance(query, str)
    query_ids = (query,) if scalar_query else tuple(query)
    if not query_ids:
        raise ValueError("query phải có ít nhất một latch")

    initial = {str(k): int(v) for k, v in instance.get("initial", {}).items()}
    events = list(instance.get("events", []))
    observed = instance.get("observed", {})

    by_slot = {}
    latch_ids = set()
    all_vars = set(initial)

    for event in events:
        slot = int(event["slot"])
        if slot < 1:
            raise ValueError("slot bắt đầu từ 1")
        if slot in by_slot:
            raise ValueError(f"có hơn một sự kiện ở slot {slot}")
        by_slot[slot] = event

        if event["type"] == "write":
            all_vars.add(event["var"])
            if event["who"] not in ("agent", "ext"):
                raise ValueError("who phải là 'agent' hoặc 'ext'")
        elif event["type"] == "latch":
            lid = event["id"]
            if lid in latch_ids:
                raise ValueError(f"trùng latch id: {lid}")
            latch_ids.add(lid)
            all_vars.add(event["target"])
            all_vars.update(event["reads"])
            if not event["reads"]:
                raise ValueError("latch phải có ít nhất một read")
        else:
            raise ValueError(f"loại sự kiện không hỗ trợ: {event['type']}")

    if any(qid not in latch_ids for qid in query_ids):
        raise ValueError("query nhắc tới latch không tồn tại")
    if any(lid not in latch_ids for lid in observed):
        raise ValueError("observed nhắc tới latch không tồn tại")

    for var in all_vars:
        initial.setdefault(var, 0)

    horizon = max(by_slot, default=0)
    fact_hist = [dict(initial)]  # index p lưu trạng thái sau slot p; slot 0 là initial
    cf_hist = [dict(initial)]
    answers = set()
    visited = set()
    keep = delta + 1

    q_positions = {}
    for index, qid in enumerate(query_ids):
        q_positions.setdefault(qid, []).append(index)

    def at(history, var, p):
        if p < 0:
            return initial[var]
        return history[p][var]

    def state_signature(history):
        return tuple(_freeze(state) for state in history[-keep:])

    def visit(slot, query_values):
        if slot > horizon:
            if all(value is not None for value in query_values):
                answers.add(tuple(query_values))
            return

        # Tương lai chỉ đọc tối đa δ+1 slot gần nhất.
        key = (
            slot,
            state_signature(fact_hist),
            state_signature(cf_hist),
            tuple(query_values),
        )
        if key in visited:
            return
        visited.add(key)

        event = by_slot.get(slot)
        if event is None:
            fact_hist.append(dict(fact_hist[-1]))
            cf_hist.append(dict(cf_hist[-1]))
            visit(slot + 1, query_values)
            fact_hist.pop()
            cf_hist.pop()
            return

        if event["type"] == "write":
            new_fact = dict(fact_hist[-1])
            new_cf = dict(cf_hist[-1])
            new_fact[event["var"]] = int(event["value"])
            if event["who"] == "ext":
                new_cf[event["var"]] = int(event["value"])
            # Write agent vẫn xảy ra ở factual, bị xóa khỏi phản thực.
            fact_hist.append(new_fact)
            cf_hist.append(new_cf)
            visit(slot + 1, query_values)
            fact_hist.pop()
            cf_hist.pop()
            return

        lid = event["id"]
        target = event["target"]
        reads = event["reads"]
        obs_value = observed.get(lid)

        # Mỗi đối số chọn vị trí độc lập trong [slot-1-delta, slot-1].
        # Cùng một vị trí được dùng ở cả hai thế giới.
        position_domain = range(slot - 1 - delta, slot)
        position_domains = [position_domain for _ in reads]

        for positions in product(*position_domains):
            fact_args = tuple(
                at(fact_hist, var, p) for var, p in zip(reads, positions)
            )
            cf_args = tuple(
                at(cf_hist, var, p) for var, p in zip(reads, positions)
            )
            fact_value = apply_fixed(event["op"], fact_args)
            cf_value = apply_fixed(event["op"], cf_args)

            if obs_value is not None and fact_value != int(obs_value):
                continue

            new_fact = dict(fact_hist[-1])
            new_cf = dict(cf_hist[-1])
            new_fact[target] = fact_value
            new_cf[target] = cf_value

            new_query_values = list(query_values)
            for index in q_positions.get(lid, ()):
                new_query_values[index] = cf_value

            fact_hist.append(new_fact)
            cf_hist.append(new_cf)
            visit(slot + 1, tuple(new_query_values))
            fact_hist.pop()
            cf_hist.pop()

    visit(1, tuple(None for _ in query_ids))
    if scalar_query:
        return {row[0] for row in answers}
    return answers


def build_gadget(clauses, nvars):
    """
    Dựng gadget δ=1 cho monotone 3SAT.

    Literal là số nguyên có dấu: i nghĩa là x_i, -i nghĩa là NOT x_i.
    Mỗi clause cần đúng 3 literal cùng dấu; cho phép literal lặp.
    """
    if nvars < 3:
        raise ValueError("gadget yêu cầu nvars >= 3")

    checked = []
    for clause in clauses:
        clause = list(clause)
        if len(clause) != 3:
            raise ValueError("mỗi clause phải có đúng 3 literal")
        if any(not isinstance(lit, int) or lit == 0 or abs(lit) > nvars
               for lit in clause):
            raise ValueError("literal phải nằm trong ±1..±nvars")
        signs = {1 if lit > 0 else -1 for lit in clause}
        if len(signs) != 1:
            raise ValueError("mỗi clause phải toàn dương hoặc toàn âm")
        checked.append(clause)

    initial = {"zero": 0, "exit_src": 1}
    events = []
    observed = {}
    slot = 1

    # Mỗi x_i chọn trạng thái source ngay trước/sau một write ngoại sinh.
    # Vì write ngoại sinh được giữ trong phản thực, x_i có cùng bit ở cả hai thế giới.
    for i in range(nvars):
        source = f"src_{i}"
        xvar = f"x_{i}"
        initial[source] = 0
        events.append({
            "type": "write",
            "slot": slot,
            "var": source,
            "value": 1,
            "who": "ext",
        })
        events.append({
            "type": "latch",
            "id": f"assign_{i}",
            "slot": slot + 1,
            "target": xvar,
            "op": "copy",
            "reads": [source],
        })
        slot += 2

    # Mỗi clause: ghi literal 1, literal 2; chọn một trong hai;
    # ghi literal 3; rồi chọn giữa kết quả trước và literal 3.
    for j, clause in enumerate(checked):
        wire = f"clause_wire_{j}"
        cvar = f"clause_value_{j}"
        initial[wire] = 0

        for k in (0, 1):
            lit = clause[k]
            events.append({
                "type": "latch",
                "id": f"clause_{j}_literal_{k}",
                "slot": slot + k,
                "target": wire,
                "op": "copy" if lit > 0 else "not",
                "reads": [f"x_{abs(lit) - 1}"],
            })

        events.append({
            "type": "latch",
            "id": f"clause_{j}_select_12",
            "slot": slot + 2,
            "target": wire,
            "op": "copy",
            "reads": [wire],
        })

        lit = clause[2]
        events.append({
            "type": "latch",
            "id": f"clause_{j}_literal_2",
            "slot": slot + 3,
            "target": wire,
            "op": "copy" if lit > 0 else "not",
            "reads": [f"x_{abs(lit) - 1}"],
        })

        clause_id = f"clause_{j}_observed"
        events.append({
            "type": "latch",
            "id": clause_id,
            "slot": slot + 4,
            "target": cvar,
            "op": "copy",
            "reads": [wire],
        })
        observed[clause_id] = 1
        slot += 5

    # Hai latch thoát: e' luôn 0; write agent 1->0 bị xóa nên f' luôn 1.
    events.append({
        "type": "latch",
        "id": "e",
        "slot": slot,
        "target": "e",
        "op": "copy",
        "reads": ["zero"],
    })
    events.append({
        "type": "write",
        "slot": slot + 1,
        "var": "exit_src",
        "value": 0,
        "who": "agent",
    })
    events.append({
        "type": "latch",
        "id": "f",
        "slot": slot + 2,
        "target": "f",
        "op": "copy",
        "reads": ["exit_src"],
    })

    return {
        "delta": 1,
        "initial": initial,
        "events": events,
        "observed": observed,
        "nvars": nvars,
        "clauses": checked,
    }


def formula_sat(clauses, nvars):
    """SAT vét cạn cho các công thức nhỏ."""
    for mask in range(1 << nvars):
        assignment = {
            i + 1: (mask >> i) & 1
            for i in range(nvars)
        }

        def literal_true(lit):
            value = assignment[abs(lit)]
            return bool(value) if lit > 0 else not bool(value)

        if all(any(literal_true(lit) for lit in clause) for clause in clauses):
            return True
    return False


def random_monotone_formula(rng, nvars, nclauses):
    formula = []
    for _ in range(nclauses):
        sign = rng.choice((-1, 1))
        formula.append([
            sign * rng.randint(1, nvars)
            for _ in range(3)
        ])
    return formula


def main():
    rng = random.Random(5903)
    cases = []

    # Các công thức SAT ngẫu nhiên.
    for _ in range(24):
        nvars = rng.randint(3, 5)
        nclauses = rng.randint(2, 8)
        while True:
            clauses = random_monotone_formula(rng, nvars, nclauses)
            if formula_sat(clauses, nvars):
                cases.append((clauses, nvars))
                break

    # Các công thức UNSAT có lõi x1 ∧ NOT(x1), cộng clause ngẫu nhiên.
    for _ in range(24):
        nvars = rng.randint(3, 5)
        nclauses = rng.randint(2, 8)
        clauses = [[1, 1, 1], [-1, -1, -1]]
        clauses.extend(
            random_monotone_formula(rng, nvars, nclauses - 2)
        )
        cases.append((clauses, nvars))

    rng.shuffle(cases)
    errors = 0
    sat_count = 0
    unsat_count = 0

    for clauses, nvars in cases:
        expected = formula_sat(clauses, nvars)
        sat_count += int(expected)
        unsat_count += int(not expected)

        instance = build_gadget(clauses, nvars)
        possible_pairs = oracle(instance, ("e", "f"))
        predicted = (0, 1) in possible_pairs
        if predicted != expected:
            errors += 1

    print(f"Ca kiểm tra: {len(cases)} (SAT={sat_count}, UNSAT={unsat_count})")
    print(f"Số sai: {errors}")


if __name__ == "__main__":
    main()
```
### END oracle59c.py

Oracle duyệt các vị trí đọc trong cửa sổ và gộp trạng thái tương đương: hai nhánh chỉ khác lịch sử cũ hơn cửa sổ đọc, nhưng giống trạng thái gần đây cùng kết quả query, có cùng mọi tiếp diễn khả dĩ. `main()` dựng 48 công thức nhỏ, gồm SAT và UNSAT, rồi so sự hiện diện của `(0, 1)` với SAT vét cạn.

Không sửa tệp hay ghi nhật ký Codex, theo giới hạn bạn đặt.
rc 0
