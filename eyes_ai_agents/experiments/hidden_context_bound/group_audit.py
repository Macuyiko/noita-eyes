import itertools
import json
import math

from run import HERE, SOURCE, digest


def determinant(rows):
    m = [list(r) for r in rows]
    denominator = sign = 1
    for i in range(len(m) - 1):
        k = next((j for j in range(i, len(m)) if m[j][i]), None)
        if k is None:
            return 0
        if k != i:
            m[i], m[k] = m[k], m[i]
            sign = -sign
        pivot = m[i][i]
        for j in range(i + 1, len(m)):
            for k in range(i + 1, len(m)):
                value = m[j][k] * pivot - m[j][i] * m[i][k]
                m[j][k], remainder = divmod(value, denominator)
                assert not remainder
            m[j][i] = 0
        denominator = pivot
    return sign * m[-1][-1]


def index(size, relations):
    rows = [tuple(w.count(i) - w.count(-i) for i in range(1, size + 1))
            for w in relations]
    return math.gcd(*(determinant(m) for m in itertools.combinations(rows, size)))


def main():
    receipt = HERE / "group.json"
    data = json.loads(receipt.read_bytes())
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert data["hashes"]["corpus.json"] == digest(SOURCE)
    maps = [dict(zip(rows[a][s:s+n], rows[b][t:t+n], strict=True))
            for a, s, b, t, n in data["windows"]]
    checks = {}
    for name, r in data["results"].items():
        dup = set(r["duplicated"])
        moves = {}
        for j, m in enumerate(maps, 1):
            moves[j] = {x: y for x, y in m.items() if not ({x, y} & dup)}
            moves[-j] = {y: x for x, y in moves[j].items()}

        def follow(start, word):
            x = start
            for move in word:
                x = moves[move].get(x)
                if x is None:
                    break
            return x

        # Free reduction and word inversion preserve the closed path.
        assert all(any(follow(x, w) == x for x in range(83)) for w in r["relations"])
        assert index(4, r["relations"]) == r["abelianization_order"]
        lifted = []
        for q in r["quotients"]:
            order = index(q["generators"], q["lifted"])
            assert order == q["abelianization_order"]
            lifted.append(order)
        checks[name] = [r["abelianization_order"], lifted]
    output = dict(group_sha256=digest(receipt), audit_sha256=digest(HERE / "group_audit.py"),
                  checked_orders=checks)
    (HERE / "group_audit.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
