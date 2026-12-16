import itertools
import json
from pathlib import Path

from forecast import HERE, SOURCE, sha
from run import WINDOWS


def closure(windows, maps=(), reversible=False):
    labels = list(range(83))
    trace = []

    def merge(x, y, reason):
        a, b = labels[x], labels[y]
        if a == b:
            return False
        trace.append((x, y, reason))
        labels[:] = [a if v == b else v for v in labels]
        return True

    changed = True
    while changed:
        changed = False
        for j, edges in windows:
            for i, (x, y) in enumerate(edges):
                if labels[x] == labels[y]:
                    for k in range(0 if reversible else i + 1, len(edges)):
                        changed |= merge(*edges[k], ("aligned", j, i, k))
                    break
        for j, edges in maps:
            for (x, y), (a, b) in itertools.combinations(edges, 2):
                if labels[x] == labels[a]:
                    changed |= merge(y, b, ("transport", j, x, a))
                if labels[y] == labels[b]:
                    changed |= merge(x, a, ("inverse", j, y, b))
    groups = sorted({tuple(x for x in range(83) if labels[x] == v)
                     for v in labels}, key=lambda g: (-len(g), g))
    return groups[0], trace


def independent(windows, maps=(), reversible=False):
    equal = {(x, x) for x in range(83)}
    rules = []
    for _, edges in windows:
        rules.extend((edge, later) for i, edge in enumerate(edges)
                     for later in edges[0 if reversible else i+1:])
    for _, edges in maps:
        for (a, b), (x, y) in itertools.combinations(edges, 2):
            rules.extend([((a, x), (b, y)), ((b, y), (a, x))])
    while True:
        before = len(equal)
        equal.update(conclusion for premise, conclusion in rules if premise in equal)
        equal.update((y, x) for x, y in equal.copy())
        for y in range(83):
            neighbors = [x for x in range(83) if (x, y) in equal]
            equal.update(itertools.product(neighbors, repeat=2))
        if len(equal) == before:
            return min((tuple(y for y in range(83) if (x, y) in equal)
                        for x in range(83)), key=lambda g: (-len(g), g))


def controls():
    def walk(state, word, hidden):
        group, slot = state
        result = [3 * group + slot]
        for step in word:
            group = (group + (step if not hidden or slot == 0 else -step)) % 3
            result.append(3 * group + slot)
        return result

    word = (1, 2, 2, 1)
    plain = [walk((0, slot), word, False) for slot in (0, 1)]
    assert all(x // 3 == y // 3 for x, y in zip(*plain))
    edges = list(zip(*plain))
    largest, _ = closure([(0, edges)])
    assert len(largest) <= 3
    hidden = [walk((0, slot), word, True) for slot in (0, 1)]
    assert hidden[0][0] // 3 == hidden[1][0] // 3
    assert hidden[0][1] // 3 != hidden[1][1] // 3
    assert all(len({((g + (step if slot == 0 else -step)) % 3, slot)
                    for g in range(3) for slot in range(2)}) == 6 for step in word)
    return dict(autonomous=plain, hidden=hidden)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    assert {row[1] for row in rows.values()} == {66}
    windows = []
    for i, (a, s, b, t, n) in enumerate(WINDOWS):
        edges = list(zip(rows[a][s:s+n], rows[b][t:t+n], strict=True))
        assert len(edges) == n
        windows.append((i, edges))
    checks = {}
    backward = {}
    for size in range(1, 5):
        for subset in itertools.combinations(windows, size):
            name = str(tuple(i for i, _ in subset))
            group, trace = closure(subset)
            assert group == independent(subset)
            checks[name] = dict(group=group, trace=trace)
            group, trace = closure(subset, reversible=True)
            assert group == independent(subset, reversible=True)
            backward[name] = dict(group=group, trace=trace)
    extra = {}
    reversible_extra = {}
    for index in range(3):
        group, trace = closure([windows[-1]], [windows[index]])
        assert group == independent([windows[-1]], [windows[index]])
        extra[index] = dict(group=group, trace=trace)
        group, trace = closure([windows[-1]], [windows[index]], reversible=True)
        assert group == independent([windows[-1]], [windows[index]], reversible=True)
        reversible_extra[index] = dict(group=group, trace=trace)
    result = dict(hashes={p.name: sha(p) for p in (SOURCE, Path(__file__), HERE / "run.py",
                                                    HERE / "AUTONOMOUS_PLAN.md")},
                  coordinates="zero-based header-inclusive; offsets relative to each window",
                  windows=WINDOWS, controls=controls(), forward=checks, added_transport=extra,
                  bidirectional=backward, reversible_added_transport=reversible_extra)
    (HERE / "autonomous.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({k: len(v["group"]) for k, v in checks.items()})
    print({k: len(v["group"]) for k, v in backward.items()})
    print({k: (len(v["group"]), v["trace"]) for k, v in reversible_extra.items()})


if __name__ == "__main__":
    main()

