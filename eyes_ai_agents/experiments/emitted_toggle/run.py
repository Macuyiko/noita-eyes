import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = [
    "data/corpus.json",
    "experiments/xgak_policy_closure/result.json",
    "experiments/switched_reads/result.json",
    "experiments/emitted_toggle/PLAN.md",
    "experiments/emitted_toggle/run.py",
]


def collision(rows, states):
    seen = {}
    for n, t, bit in states:
        v = rows[n][t]
        if v in seen and seen[v][2] != bit:
            a, b = seen[v], (n, t, bit)
            assert rows[a[0]][a[1]] == rows[b[0]][b[1]] == v and a[2] != b[2]
            return [v, a, b]
        seen[v] = (n, t, bit)
    return None


def free_lookup(rows, start4, start5, length, groups=()):
    # Each graph component has one shared toggle.
    parent = list(range(83))

    def root(v):
        while parent[v] != v:
            v = parent[v]
        return v

    for a, b in zip(rows["E4"][start4:start4 + length], rows["E5"][start5:start5 + length], strict=True):
        parent[root(a)] = root(b)
    for group in groups:
        values = sorted({rows[n][t] for n, t in group})
        for v in values[1:]:
            parent[root(v)] = root(values[0])
    odd = set()
    for v in rows["E4"][1:start4] + rows["E5"][1:start5]:
        odd.symmetric_difference_update({root(v)})
    components = [[v for v in range(83) if root(v) == k] for k in sorted(odd)]
    if not odd:
        return None
    selected = [v for v in range(83) if root(v) == min(odd)]
    bits = []
    for n, start in [("E4", start4), ("E5", start5)]:
        running = 0
        for t, v in enumerate(rows[n][1:], 1):
            if start <= t <= start + length:
                bits.append((n, t - start, running))
            running ^= v in selected
        if start + length == len(rows[n]):
            bits.append((n, length, running))
    assert len(bits) == 2 * (length + 1)
    assert all(a[1] == b[1] and a[2] != b[2] for a, b in zip(bits[:length+1], bits[length+1:], strict=True))
    return components


def main():
    assert free_lookup({"E4": [0, 1, 3], "E5": [0, 2, 4]}, 2, 2, 1) == [[1], [2]]
    assert free_lookup({"E4": [0, 1, 1], "E5": [0, 2, 2]}, 2, 2, 1) is None
    assert collision({"A": [1], "B": [1]}, [("A", 0, 1), ("B", 0, 0)]) is not None
    corpus, policy, switched = [json.loads((ROOT / p).read_bytes()) for p in FILES[:3]]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    groups = [{(n, t + 1) for n, t in g}
              for g in next(p["groups"] for p in policy["policies"] if p["name"] == "full139")]
    conflict, = switched["policies"]["full139"]["conflicts"]
    cases = []
    for cover in conflict["covers"]:
        selected = {("E4", t) for t in cover}
        global_states = [(n, t, int(bool(g & selected))) for g in groups for n, t in sorted(g)]
        local_states = [(n, t + delta, int(t in cover)) for t in range(51, 98)
                        for n, delta in [("E4", 0), ("E5", 1)]]
        cases.append(dict(cover=cover, global_collision=collision(rows, global_states),
                          local_collision=collision(rows, local_states)))
    free = free_lookup(rows, 51, 52, 47)
    global_free = free_lookup(rows, 51, 52, 47, groups)
    if global_free is not None:
        active = set(global_free[0])
        assert all(len({rows[n][t] in active for n, t in g}) == 1 for g in groups)
    result = dict(hashes={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in FILES},
                  cases=cases, free=free, global_free=global_free)
    print(cases, free, global_free)
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
