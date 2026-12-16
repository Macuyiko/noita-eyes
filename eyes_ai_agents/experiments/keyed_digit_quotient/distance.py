import itertools
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = runpy.run_path(str(HERE / "run.py"))
Q = 83


def bucket(c, axis):
    digits = (c // 25, c // 5 % 5, c % 5)
    return tuple(v for i, v in enumerate(digits) if i != axis)


def conflicts(maps, orbits, rejected, axis):
    original = [bucket(c, axis) for c in range(Q)]
    result = set()
    for table in maps:
        for x, y in itertools.combinations(table, 2):
            u, v = table[x], table[y]
            if (original[x] == original[y]) != (original[u] == original[v]):
                result.add(tuple(sorted({x, y, u, v})))
    for i in rejected:
        for x, y in orbits[i]:
            if original[x] == original[y]:
                result.add((x, y))
    # Eliminate supersets of a smaller, already required choice.
    minimal = []
    for conflict in sorted(result, key=lambda x: (len(x), x)):
        if not any(set(core).issubset(conflict) for core in minimal):
            minimal.append(conflict)
    return minimal
