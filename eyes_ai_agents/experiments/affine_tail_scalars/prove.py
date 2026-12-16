import hashlib
import itertools
import json
from collections import defaultdict, deque
from math import prod
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83
SPANS = (("W1", 37, 50), ("W1", 67, 80), ("E2", 42, 55), ("E2", 77, 90), ("E1", 37, 50))
MODES = ("integer", "mod83")


def source_rows(data):
    full = json.loads(data)["full"]
    assert sum(map(len, full.values())) == 1036
    rows = list(zip(*(full[panel][start:end] for panel, start, end in SPANS)))
    assert len(rows) == 13
    assert all(len(set(row[:4])) == 4 and row[0] == row[4] for row in rows)
    assert full["E1"][36] != full["W1"][36]
    return rows


def graph(rows, weights, mode):
    neighbors = defaultdict(list)
    for tick, (base, *rest) in enumerate(rows):
        for copy, destination in enumerate(rest[:3]):
            edge = [tick, copy, 1]
            neighbors[base].append((destination, edge))
            neighbors[destination].append((base, [tick, copy, -1]))

    seen = {}
    for root in neighbors:
        if root in seen:
            continue
        zero = (0, 0, 0)
        seen[root] = (zero, [])
        point_owner = {zero: root}
        pending = deque([root])
        while pending:
            x = pending.popleft()
            old, path = seen[x]
            for y, edge in neighbors[x]:
                if y in seen:
                    continue
                tick, copy, direction = edge
                new = list(old)
                new[copy] += weights[tick] * direction
                offset = tuple(v % Q for v in new) if mode == "mod83" else tuple(new)
                if offset in point_owner:
                    other = point_owner[offset]
                    return [root, other, y, seen[other][1], [*path, edge]]
                point_owner[offset] = y
                seen[y] = (offset, [*path, edge])
                pending.append(y)
    return None


def verify_certificate(rows, weights, proof, mode):
    root, left, right, first, second = proof
    assert left != right
    displacements = []
    for destination, path in [(left, first), (right, second)]:
        x = root
        terms = [0, 0, 0]
        for tick, copy, direction in path:
            start, end = rows[tick][0], rows[tick][copy + 1]
            if direction == -1:
                start, end = end, start
            assert x == start
            x = end
            terms[copy] += weights[tick] * direction
        assert x == destination
        displacements.append(terms)
    if mode == "mod83":
        assert all((a - b) % Q == 0 for a, b in zip(*displacements))
    else:
        assert displacements[0] == displacements[1]


def analyze(rows, choices, mode):
    modulus = Q if mode == "mod83" else None
    repeats = [(i, j) for i, row in enumerate(rows) for j in range(i + 1, len(rows)) if row == rows[j]]
    results = []
    survivors = []
    for schedule in itertools.product(choices, repeat=len(rows) - 1):
        if modulus:
            returns = all(prod(schedule[i:j]) % modulus == 1 for i, j in repeats)
        else:
            returns = all(prod(schedule[i:j]) == 1 for i, j in repeats)
        if not returns:
            continue
        weights = [1]
        for scale in schedule:
            value = weights[-1] * scale
            weights.append(value % modulus if modulus else value)
        proof = graph(rows, weights, mode)
        if proof is not None:
            verify_certificate(rows, weights, proof, mode)
            results.append([schedule, proof])
        else:
            survivors.append(schedule)
    return results, survivors


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    rows = source_rows(data)
    proofs, survivors = analyze(rows, (1, -1), "integer")
    assert len(proofs) == 512 and not survivors
    # A generated constant profile with the same three repeated offsets
    # supplies a positive control for the obstruction.
    bases = list(range(13))
    for i, j in ((3, 10), (5, 8), (7, 11)):
        bases[j] = bases[i]
    plant = [tuple((base + k) % Q for k in (0, 2, 3, 7, 0)) for base in bases]
    _, plant_survivors = analyze(plant, (1, -1), "integer")
    assert (1,) * 12 in plant_survivors

    identity_pair_summary = {}
    identity_pair_proofs = {}
    for scale in range(2, Q - 1):
        candidates, unresolved = analyze(rows, (1, scale), "mod83")
        identity_pair_summary[scale] = [len(candidates), len(unresolved)]
        identity_pair_proofs[scale] = [candidates, unresolved]
    receipt = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
               "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "coordinates": "zero-based, header-inclusive, half-open",
               "spans": SPANS, "prior_exposure": True, "sign_certificates": proofs,
               "identity_pair_summary": identity_pair_summary, "identity_pair_proofs": identity_pair_proofs}
    (HERE / "proofs.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("signs", len(proofs), "identity + other", tuple(map(sum, zip(*identity_pair_summary.values()))))


if __name__ == "__main__":
    main()
