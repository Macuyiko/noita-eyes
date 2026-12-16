import hashlib
import itertools
import json
import runpy
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = runpy.run_path(str(HERE / "run.py"))
Q = 83


def closure(seed, cap, orbits, ids, blocked):
    groups = [[i] for i in range(Q)]
    component = list(range(Q))
    pending = [seed]
    queue = {seed}
    while pending:
        which = pending.pop()
        if which in blocked:
            return None
        for x, y in orbits[which]:
            a, b = component[x], component[y]
            if a == b:
                continue
            A, B = groups[a], groups[b]
            if len(A) + len(B) > cap:
                return None
            for u in A:
                for v in B:
                    implied = ids[min(u, v), max(u, v)]
                    if implied not in queue:
                        pending.append(implied)
                        queue.add(implied)
            for z in B:
                component[z] = a
            A.extend(B)
            groups[b] = []
    return [tuple(sorted(block)) for block in groups if len(block) > 1]


def reduce(orbits, cap, inventory):
    ids = {pair: i for i, orbit in enumerate(orbits) for pair in orbit}
    forced_out = set()
    rounds = []
    while True:
        invalid = set()
        valid = {}
        for i in range(len(orbits)):
            if i in forced_out:
                continue
            support = closure(i, cap, orbits, ids, forced_out)
            if support is None:
                invalid.add(i)
                continue
            # Groups larger than half the maximum slot capacity will
            # necessarily occupy different final blocks.
            if any(sum(len(block) > s for block in support) > sum(m for n, m in inventory.items() if n > s)
                   for s in range(cap // 2, cap)):
                invalid.add(i)
            else:
                valid[i] = support
        if not invalid:
            break
        forced_out |= invalid
        rounds.append(sorted(invalid))
    allowed_degrees = Counter()
    for i, edges in enumerate(orbits):
        if i not in forced_out:
            for x, y in edges:
                allowed_degrees.update((x, y))
    return forced_out, rounds, {i: allowed_degrees[i] for i in range(Q)}


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    rows = json.loads(data)["full"]
    result = []
    for trim in (0, 1):
        maps = BASE["actions"](rows, trim)
        orbits = BASE["pair_orbits"](maps)
        for axis in range(3):
            inventory = BASE["capacities"](axis)
            no, rounds, degrees = reduce(orbits, max(inventory), inventory)
            print(axis, trim, len(no), sum(len(orbits[i]) for i in no), min(degrees.values()), flush=True)
            result.append({"axis": axis, "trim": trim, "excluded": sorted(no), "rounds": rounds,
                           "remaining_degrees": degrees})
    output = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "helper_sha256": hashlib.sha256((HERE / "run.py").read_bytes()).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open",
              "prior_exposure": True, "results": result}
    (HERE / "reduction.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
