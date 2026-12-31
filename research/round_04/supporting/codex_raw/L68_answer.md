```python
import re
import unicodedata as ud
from itertools import product


def _bare(s):
    """Bỏ cả các đoạn ngoặc lồng nhau."""
    while True:
        t = re.sub(r"\([^()]*\)", "", s)
        if t == s:
            return s
        s = t


def canon(s):
    s = "".join(
        c for c in ud.normalize("NFKD", s)
        if not ud.category(c).startswith("M")
    )
    s = _bare(s.lower())
    words = "".join(c if c.isalnum() else " " for c in s).split()
    if words and words[0] in {"a", "an", "the"}:
        words = words[1:]
    return " ".join(words)


def _valid(s):
    if not s or not canon(s):
        return False
    i = next((i for i, c in enumerate(s) if c.isalpha()), len(s))
    return not s[i:].lower().startswith(
        ("none", "unknown", "unspecified", "not ")
    )


def _head(s):
    return canon(_bare(s).split(",", 1)[0])


def join(plan, rows, aliases=()):
    if any(len(p["refs"]) > 1 for p in plan):
        raise ValueError("Multiple references")

    # Tạo các lớp tương đương bằng phép hợp tập hợp.
    groups = {}
    for a, b in aliases:
        a, b = canon(a), canon(b)
        g = groups.get(a, {a}) | groups.get(b, {b})
        for x in g:
            groups[x] = g

    def names(x):
        return groups.get(x, {x})

    pools = [set() for _ in plan]
    facts = {}

    for i, s, v, _ in rows:
        if not (_valid(s) and _valid(v)):
            continue

        a, b = canon(s), canon(v)
        facts.setdefault((i, a), set()).add(b)

        # Giữ phần trước dấu phẩy để kiểm tra khớp tên.
        pools[i - 1].add((a, _head(s), b, _head(v)))

    conflicts = {
        key for key, values in facts.items()
        if len(values) > 1
    }

    def fits(assignment):
        for p, (a, h, b, j) in zip(plan, assignment):
            if p["refs"]:
                r = p["refs"][0]
                _, _, x, y = assignment[r - 1]
                if x not in names(a) and h != x and y != a:
                    return False
            else:
                text = " " + canon(p["text"]) + " "
                if not any(
                    len(n) >= 3 and " " + n + " " in text
                    for n in names(a)
                ):
                    return False
        return True

    # Vét cạn lại toàn bộ tích Descartes cho từng độ dài.
    # Không dùng kết quả tiền tố để sinh ứng viên tiếp theo.
    paths = {()}
    cut = None

    for i in range(1, len(plan) + 1):
        paths = set()
        for assignment in product(*pools[:i]):
            if fits(assignment):
                paths.add(tuple(row[2] for row in assignment))
                if len(paths) > 200000:
                    raise OverflowError("Too many paths")

        if not paths:
            cut = i
            break

    return {
        "paths": paths,
        "answers": {p[-1] for p in paths if p},
        "cut": cut,
        "conflicts": conflicts,
    }


P = [
    {"refs": [], "text": "Find Alpha"},
    {"refs": [1], "text": "Next"},
]

R = [
    (1, "Alpha", "Germany", 1),
    (2, "Germany", "Berlin", 2),
]

OK = {
    "paths": {("germany", "berlin")},
    "answers": {"berlin"},
    "cut": None,
    "conflicts": set(),
}

CASES = [
    (
        "Germany chính xác",
        P, R, (), OK,
    ),
    (
        "Germany khác East Germany",
        P,
        R[:1] + [(2, "East Germany", "Berlin", 2)],
        (),
        {"cut": 2, "paths": set(), "answers": set()},
    ),
    (
        "Bí danh đối xứng và bắc cầu",
        P,
        R[:1] + [(2, "DE", "Berlin", 2)],
        [("DE", "BRD"), ("Germany", "BRD")],
        OK,
    ),
    (
        "Quan hệ ngược chiều",
        P,
        R[:1] + [(2, "Berlin", "Germany", 2)],
        (),
        {"cut": 2, "answers": set()},
    ),
    (
        "Hằng chặng đầu phải trọn từ",
        P,
        [(1, "Alp", "Germany", 1), R[1]],
        (),
        {"cut": 1, "paths": set()},
    ),
    (
        "NONE kèm giải thích",
        P,
        [(1, "Alpha", "**NONE because no evidence", 1)],
        (),
        {"cut": 1, "conflicts": set()},
    ),
    (
        "Bộ trùng sau canon ở chunk khác",
        P,
        R + [(1, "The Alpha", "Gérmany", 9)],
        (),
        OK,
    ),
    (
        "Nhiều ứng viên cuối",
        P,
        R + [(2, "Germany", "Bonn", 3)],
        (),
        {
            "paths": {("germany", "berlin"), ("germany", "bonn")},
            "answers": {"berlin", "bonn"},
            "conflicts": {(2, "germany")},
            "cut": None,
        },
    ),
    (
        "Tên mơ hồ trong câu hỏi",
        [{"refs": [], "text": "Alpha or Bravo"}],
        [(1, "Alpha", "Red", 1), (1, "Bravo", "Blue", 1)],
        (),
        {"answers": {"red", "blue"}, "conflicts": set()},
    ),
    (
        "Mâu thuẫn dù một nhánh đứt",
        P,
        R + [(1, "Alpha", "France", 3)],
        (),
        {"conflicts": {(1, "alpha")}, "answers": {"berlin"}},
    ),
    (
        "Đảo thứ tự hàng",
        P,
        R[::-1],
        (),
        OK,
    ),
    (
        "Appleton, Wisconsin khớp Appleton",
        P,
        [
            (1, "Alpha", "Appleton, Wisconsin", 1),
            (2, "Appleton", "Fox", 2),
        ],
        (),
        {"paths": {("appleton wisconsin", "fox")}, "cut": None},
    ),
    (
        "Nhiều tham chiếu dù bảng rỗng",
        P + [{"refs": [1, 2], "text": "Both"}],
        [],
        (),
        {"raises": ValueError},
    ),
    (
        "Đường sai hoàn chỉnh che đường đúng đứt",
        P,
        [
            (1, "Alpha", "France", 3),  # Nhánh đúng giả định.
            (1, "Alpha", "Germany", 1),
            (2, "Germany", "Berlin", 2),
        ],
        (),
        {
            "cut": None,
            "paths": {("germany", "berlin")},
            "conflicts": {(1, "alpha")},
        },
    ),
    (
        "Giá trị thiếu",
        P,
        R[:1] + [(2, "Germany", None, 2)],
        (),
        {"cut": 2, "answers": set()},
    ),
    (
        "Bí danh của hằng chặng đầu",
        [{"refs": [], "text": "Find Deutschland"}, P[1]],
        R,
        [("Alpha", "Deutschland")],
        OK,
    ),
    (
        "Hai địa danh cùng tiền tố không tự khớp",
        P,
        [
            (1, "Alpha", "Appleton, Wisconsin", 1),
            (2, "Appleton, Minnesota", "Fox", 2),
        ],
        (),
        {"cut": 2, "paths": set()},
    ),
    (
        "Chủ thể thiếu và giá trị rỗng sau canon",
        P,
        [
            (1, "Unknown entity", "Germany", 1),
            (1, "Alpha", "(missing)", 2),
            (1, "", "France", 3),
        ],
        (),
        {"cut": 1, "conflicts": set()},
    ),
    (
        "Tham chiếu vượt qua chặng liền trước",
        P + [{"refs": [1], "text": "Another relation"}],
        R + [(3, "Germany", "Europe", 3)],
        (),
        {"paths": {("germany", "berlin", "europe")}},
    ),
]


def test_cases():
    for name, plan, rows, aliases, expected in CASES:
        try:
            result = join(plan, rows, aliases)
        except (ValueError, OverflowError) as exc:
            if expected.get("raises") is type(exc):
                continue
            raise AssertionError(name) from exc

        assert "raises" not in expected, name
        for key, value in expected.items():
            assert result[key] == value, (
                name, key, result[key], value
            )


if __name__ == "__main__":
    test_cases()
    print(f"PASS {len(CASES)}")
```

**Rà soát lỗi có thể đổi kết luận**

- `jr1b.py:25` cắt âm thầm ở 20.000 đường trước khi khử trùng. Đảo hàng có thể đổi đáp án, điểm đứt và Dᵢ.
- `far` chọn một đáp án theo độ khớp, số lần xuất hiện rồi thứ tự chữ. Bộ trùng tạo phiếu giả. `perm` chỉ kiểm đáp án thắng, bỏ sót thay đổi tập đường.
- `step` tự suy diễn nhiều tham chiếu. `walk` vẫn truyền NONE sau đọc lại. Đường sai hoàn chỉnh ngăn đọc lại nhánh đúng bị đứt.
- `jr1.py:14` dùng `U.same` với dung sai ba từ. Nếu `same` cho phép tập con, Germany/East Germany có thể được chấm đúng. Chưa xác nhận vì ngoài phạm vi đọc.
- `cl` nằm trong `jr1b.py`. Việc bỏ ngoặc có thể nhập hai thực thể khác nhau. Điểm “khoá” cũng đã chịu `cl` ở các nhánh mới, khiến so sánh với baseline thiếu đồng nhất.
- `Dᵢ` đo thay đổi đáp án được chọn, chưa chứng minh chunk chứa bằng chứng thiết yếu.

**Quy ước:** Chặng đánh số từ 1, chỉ tham chiếu ngược. Giới hạn tính trên tuple giá trị phân biệt từng tiền tố. Xung đột tính cả bộ hợp lệ không tới được. `raises` biểu diễn ngoại lệ trong kỳ vọng.

Đã chạy 15 ca đầu trên bản nháp, đều đạt. Bốn ca bổ sung chưa chạy.