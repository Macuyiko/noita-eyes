"""Exact offset search for a shared periodic clock which precludes doubles."""
import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / "data/corpus.json"
CAP = 100_000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def occurrences(rows):
    result = []
    for row in rows:
        by_label = defaultdict(list)
        for pos, label in enumerate(row):
            by_label[label].append(pos)
        result.append(by_label)
    return result


def differences(rows):
    index = occurrences(rows)
    out = {}
    for i, j in combinations(range(len(rows)), 2):
        out[i, j] = {
            a - b + delta for label in index[i].keys() & index[j].keys()
            for a in index[i][label] for b in index[j][label] for delta in (-1, 1)
        }
    return index, out


def search(period, index, gaps, root):
    for row, labels in enumerate(index):
        for label, times in labels.items():
            by_phase = {}
            for pos in times:
                phase = pos % period
                neighbor = (phase - 1) % period
                other = (phase + 1) % period
                if period == 1:
                    return {"status": "local", "collision": [row, label, pos, pos]}
                if neighbor in by_phase or other in by_phase:
                    return {"status": "local", "collision": [row, label, pos,
                            by_phase[neighbor] if neighbor in by_phase else by_phase[other]]}
                by_phase[phase] = pos
    full = (1 << period) - 1
    masks = {}
    for (i, j), signed in gaps.items():
        residues = {v % period for v in signed}
        if len(residues) == period:
            return {"status": "pair", "pair": [i, j]}
        masks[i, j] = full ^ sum(1 << r for r in residues)
        masks[j, i] = full ^ sum(1 << ((-r) % period) for r in residues)

    def rotated(mask, shift):
        return ((mask << shift) | (mask >> (period - shift))) & full

    nodes = 0
    assignment = {root: 0}

    def visit(domains):
        nonlocal nodes
        if not domains:
            return [assignment[i] for i in range(len(index))]
        i = min(domains, key=lambda k: domains[k].bit_count())
        values = domains[i]
        while values:
            bit = values & -values
            values ^= bit
            pos = bit.bit_length() - 1
            nodes += 1
            if nodes > CAP:
                raise TimeoutError
            revised = {j: menu & rotated(masks[i, j], pos)
                       for j, menu in domains.items() if j != i}
            if all(revised.values()):
                assignment[i] = pos
                found = visit(revised)
                if found is not None:
                    return found
                del assignment[i]
        return None

    try:
        placements = visit({i: masks[root, i] for i in range(len(index)) if i != root})
    except TimeoutError:
        return {"status": "unknown", "nodes": CAP}
    return {"status": "fit" if placements is not None else "exhausted",
            "offsets": placements, "nodes": nodes}


def minimum(rows):
    index, gaps = differences(rows)
    root = max(range(len(rows)), key=lambda i: len(rows[i]))
    outcomes = []
    for period in range(1, sum(map(len, rows)) + len(rows) + 1):
        outcome = search(period, index, gaps, root)
        outcomes.append(outcome)
        if outcome["status"] == "fit":
            palettes = [set() for _ in range(period)]
            for row, offset in zip(rows, outcome["offsets"], strict=True):
                for pos, value in enumerate(row):
                    palettes[(pos + offset) % period].add(value)
            assert all(not menu & palettes[(p+1) % period] for p, menu in enumerate(palettes))
            return {"outcomes": outcomes, "first_fit": period,
                    "max_observed_palette": max(map(len, palettes))}
    raise AssertionError("guarded concatenation should fit")


def shuffle(row, rng):
    # Keep raw [0:3), with the last symbol of that prefix as the trail start.
    outgoing = defaultdict(list)
    for a, b in zip(row[2:], row[3:]):
        outgoing[a].append(b)
    for values in outgoing.values():
        rng.shuffle(values)
    stack = [row[2]]
    path = []
    while stack:
        if outgoing[stack[-1]]:
            stack.append(outgoing[stack[-1]].pop())
        else:
            path.append(stack.pop())
    shuffled = row[:2] + path[::-1]
    assert shuffled[:3] == row[:3] and shuffled[-1] == row[-1]
    assert Counter(zip(row, row[1:])) == Counter(zip(shuffled, shuffled[1:]))
    return shuffled


def plant(lengths, period):
    rng = random.Random(112700 + period)
    labels = list(range(83))
    rng.shuffle(labels)
    if period % 2 == 0:
        variations = [rng.sample(labels[:41], 37) if p % 2 == 0
                      else rng.sample(labels[41:], 37) for p in range(period)]
    else:
        starts = [(p * (period // 2) * 83 // period) % 83 for p in range(period)]
        variations = [[labels[(start + i) % 83] for i in range(37)] for start in starts]
    offsets = [rng.randrange(period) for _ in lengths]
    inputs = [[rng.randrange(37) for _ in range(length)] for length in lengths]
    rows = [[variations[(i+offset) % period][letter] for i, letter in enumerate(word)]
            for offset, word in zip(offsets, inputs, strict=True)]
    key = {"palettes": variations, "offsets": offsets}
    return rows, {"key": key, "key_sha256": sha(json.dumps(key, sort_keys=True).encode()),
                  "inputs": inputs}


def main():
    data = json.loads(CORPUS.read_bytes())
    target = [data["full"][name] for name in data["names"]]
    assert sum(map(len, target)) == 1036
    cases = {}
    for cut, period in ((0, 14), (1, 16)):
        before = set(cases)
        rows = [row[cut:] for row in target]
        control, key = plant(list(map(len, rows)), period)
        cases[f"plant-{cut}"] = dict(rows=control, **key, train=minimum(control[:7]),
                                    full=minimum(control))
        odd, odd_key = plant(list(map(len, rows)), period - 1)
        cases[f"odd-{cut}"] = dict(rows=odd, **odd_key, train=minimum(odd[:7]), full=minimum(odd))
        shared = next([i, j, t+cut, a[t]] for t in range(min(map(len, rows))-1)
                      for i, a in enumerate(rows) for j, b in enumerate(rows) if a[t] == b[t+1])
        cases[f"eyes-{cut}"] = dict(rows=rows, full=minimum(rows), common_reset_collision=shared)
        for seed in (112701, 112702):
            rng = random.Random(seed)
            shaped = [shuffle(row, rng)[cut:] for row in target]
            cases[f"euler-{cut}-{seed}"] = dict(rows=shaped, full=minimum(shaped))
        for name in sorted(cases.keys() - before):
            case = cases[name]
            print(name, case["full"]["first_fit"],
                  Counter(x["status"] for x in case["full"]["outcomes"]), flush=True)
    out = {"corpus_sha256": sha(CORPUS.read_bytes()), "producer_sha256": sha(Path(__file__).read_bytes()),
           "budget": CAP, "cases": cases}
    (HERE / "result.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
