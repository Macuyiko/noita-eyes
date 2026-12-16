import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE.parent / "large_eye_orbits" / "result.json"
LABELS = 83
NODE_CAP = 50000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def labels(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def maximal(groups):
    unique = sorted(set(groups), key=lambda m: (-m.bit_count(), m))
    retained = []
    for g in unique:
        if not any(g & p == g for p in retained):
            retained.append(g)
    return tuple(sorted(retained))


def build(rows, specs, trim):
    values = {(p, i): c for p, row in rows.items() for i,c in enumerate(row)}
    roots = {key: key for key in values}

    def find(x):
        while roots[x] != x:
            roots[x] = roots[roots[x]]
            x = roots[x]
        return x

    for p,a,q,b,n in specs:
        for i in range(trim, n):
            roots[find((p,a+i))] = find((q,b+i))
    joined = defaultdict(list)
    for key in values:
        joined[find(key)].append(key)
    groups = sorted(joined.values())
    masks = [sum(1 << i for i in {values[key] for key in g}) for g in groups]
    return masks, groups


def local_bound(groups, symbol):
    touches = [g for g in groups if (g >> symbol) & 1]
    best = LABELS
    for cardinal in range(1 << (len(touches)-1)):
        union = [touches[0], 0]
        for i,g in enumerate(touches[1:]):
            union[(cardinal >> i) & 1] |= g
        best = min(best, max(g.bit_count() for g in union))
    return best


def choose(groups, width):
    uses = [[] for _ in range(LABELS)]
    for m in groups:
        for c in labels(m):
            uses[c].append(m)
    selected = None
    scale = len(groups)+1
    score = None
    for seen in uses:
        if len(seen) <= 2:
            continue
        for triple in itertools.combinations(seen, 3):
            pairs = [(a,b) for a,b in itertools.combinations(triple,2) if (a|b).bit_count() <= width]
            if not pairs:
                return ()
            key = len(pairs)*scale-max((a|b).bit_count() for a,b in pairs)
            if score is None or key < score:
                score, selected = key, tuple(pairs)
    return selected


def find_cover(initial, width):
    visited = set()
    contradictions = 0
    exhausted = False

    def visit(groups):
        nonlocal contradictions, exhausted
        if groups in visited:
            return None
        if len(visited) >= NODE_CAP:
            exhausted = True
            return None
        visited.add(groups)
        choices = choose(groups, width)
        if choices is None:
            return groups
        if not choices:
            contradictions += 1
        for a,b in sorted(choices, key=lambda p: ((p[0]|p[1]).bit_count(), p)):
            combined = maximal([x for x in groups if x not in (a,b)]+[a|b])
            fit = visit(combined)
            if fit is not None:
                return fit
        return None

    result = visit(initial)
    return dict(status="SAT" if result is not None else "UNKNOWN" if exhausted else "UNSAT",
                visited=len(visited), leaf_conflicts=contradictions,
                cover=None if result is None else [list(labels(g)) for g in result])


def complete(groups, width, cover):
    slots = [set(g) for g in cover]
    while len(slots) > 37:
        available = [(len(a|b), i, j) for i,a in enumerate(slots) for j,b in enumerate(slots[i+1:],i+1)
                     if len(a|b) <= width]
        if not available:
            return None
        _, i, j = min(available)
        slots[i].update(slots.pop(j))
    for group in slots:
        if len(group) == 1:
            spare = next((c for c in range(LABELS) if c not in group and
                          sum(c in p for p in slots) < 2), None)
            if spare is None:
                return None
            group.add(spare)
    additions = [i for i in range(LABELS) if sum(i in p for p in slots) == 1]
    needed = 2*(37-len(slots))
    if len(additions) < needed:
        return None
    slots.extend({a,b} for a,b in zip(additions[:needed:2], additions[1:needed:2], strict=True))
    requested = [set(labels(g)) for g in groups]
    assignments = [next(i for i,g in enumerate(slots) if request <= g) for request in requested]
    for i,g in enumerate(slots):
        if i in assignments:
            continue
        candidate = next((j for j,h in enumerate(requested) if len(h) == 1 and h <= g and
                          assignments.count(assignments[j]) > 1), None)
        if candidate is None:
            return None
        assignments[candidate] = i
    return dict(palettes=[sorted(g) for g in slots], assignment=assignments)


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    previous = SOURCE.read_bytes()
    source = json.loads(previous)
    assert source["corpus_sha256"] == sha(raw)
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    specs = source["spans"][:8]
    tests = []
    for trim in (0,1):
        raw_groups, positions = build(rows, specs, trim)
        groups = maximal(raw_groups)
        local = [local_bound(groups,c) for c in range(LABELS)]
        attempts = []
        for width in range(max(local), 17):
            record = find_cover(groups, width)
            record["width"] = width
            if record["status"] == "SAT":
                record["full37"] = complete(raw_groups, width, record["cover"])
            attempts.append(record)
            print(trim, width, record["status"], record["visited"],
                  bool(record.get("full37")), flush=True)
            if record.get("full37"):
                break
        tests.append(dict(trim=trim, maximal=[list(labels(g)) for g in groups], local_bounds=local,
                          groups=positions, attempts=attempts))
    packet = dict(corpus_sha256=sha(raw), prior_sha256=sha(previous),
                  source_sha256=sha(Path(__file__).read_bytes()), spans=specs, prior_exposure=True,
                  coordinates="zero-based, header-inclusive, half-open", node_budget=NODE_CAP, tests=tests)
    (HERE / "result.json").write_text(json.dumps(packet, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
