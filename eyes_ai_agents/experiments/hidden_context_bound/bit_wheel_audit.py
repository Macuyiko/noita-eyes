import json
from collections import Counter

from decoder import inputs
from run import HERE, SOURCE, digest


def main():
    source = HERE / "bit_wheel.json"
    data = json.loads(source.read_bytes())
    assert data["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    ties = inputs()
    phase = {}
    for p, row in rows.items():
        for flip in (11, 30, 63, 82):
            phase[p, flip] = [int(row[1] == flip), 0] + [
                row[2:i+1].count(flip) % 2 for i in range(2, len(row))]
    checked = 0
    for r in data["results"]:
        if "collision" not in r:
            continue
        flip, banks = r["flip"], r["banks"]

        def diff(pos):
            p, i = pos
            b, c = phase[p, flip][i-1:i+1]
            sign = -1 if r["reverse"] and b else 1
            x, y = rows[p][i-1:i+1]
            if banks == 2:
                x, y = x + 83*b, y + 83*c
            out = Counter()
            out[x] -= sign
            out[y] += sign
            return out

        orders = []
        for group in ties[r["cases"][0]]:
            parts = [group]
            if r.get("independent"):
                parts = [[(p, i) for p, i in group if phase[p, flip][i-1] == b]
                         for b in range(2)]
            for g in parts:
                orders.extend(zip(g, g[1:]))
        proof = Counter()
        for i, factor in r["combination"]:
            a, b = orders[i]
            for sign, pos in ((factor, a), (-factor, b)):
                for key, value in diff(pos).items():
                    proof[key] += sign * value
        x, y = r["collision"]
        assert x % 83 != y % 83 and x // 83 == y // 83
        assert {k: v % 83 for k, v in proof.items() if v % 83} == {x: 1, y: 82}
        checked += 1
    output = dict(receipt_sha256=digest(source), code_sha256=digest(HERE / "bit_wheel_audit.py"),
                  checked=checked)
    (HERE / "bit_wheel_audit.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
