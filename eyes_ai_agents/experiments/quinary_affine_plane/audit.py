import hashlib
import itertools
import json
from math import gcd
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/large_eye_orbits/result.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def maps_from(rows, windows, trim):
    result = []
    for p, i, q, j, n in windows:
        pairs = list(zip(rows[p][i + trim:i + n], rows[q][j + trim:j + n], strict=True))
        f = dict(pairs)
        assert len(f) == len(set(f.values())) and all(f[x] == y for x, y in pairs)
        result.append(f)
    return result


def certificate(maps, moves, labels, axis, clique):
    maps = [{x: y for x, y in f.items() if x in labels} for f in maps]
    assert all(y in labels for f in maps for y in f.values())
    facts = [(d, a, b) for d in range(2) for a, b in itertools.combinations(sorted(labels), 2)]
    owner = {key: key for key in facts}

    def root(key):
        while key != owner[key]:
            key = owner[key]
        return key

    for f, permutation in zip(maps, moves, strict=True):
        for a, b in itertools.combinations(sorted(f), 2):
            x, y = sorted((f[a], f[b]))
            for d, e in enumerate(permutation):
                owner[root((e, x, y))] = root((d, a, b))
    by_base = {}
    for fact in facts:
        by_base.setdefault(root(fact), []).append(fact)

    def contradict(seed):
        accepted = {seed}
        groups = [{x: {x} for x in labels} for _ in range(2)]
        while True:
            after = set(accepted)
            for item in accepted:
                for d, a, b in by_base[item]:
                    take = groups[d][a] | groups[d][b]
                    if len(take) > 20:
                        return True
                    for x in take:
                        groups[d][x] = take
            for d, layer in enumerate(groups):
                for group in {tuple(sorted(s)) for s in layer.values()}:
                    after.update(root((d, a, b)) for a, b in itertools.combinations(group, 2))
            if after == accepted:
                return False
            accepted = after

    return all(contradict(seed) for seed in {root((axis, a, b)) for a, b in itertools.combinations(clique, 2)})


def decode(n):
    return n // 25, n // 5 % 5, n % 5


def main():
    corpus = (ROOT / "data/corpus.json").read_bytes()
    rows = json.loads(corpus)["full"]
    payloads = {name: (HERE / name).read_bytes() for name in ("result.json", "fit.json", "orbit.json")}
    original, fit, orbit = map(json.loads, payloads.values())
    prior = PRIOR.read_bytes()
    assert all(r["corpus_sha256"] == sha(corpus) for r in (original, fit, orbit))
    assert original["source_sha256"] == sha((HERE / "run.py").read_bytes())
    assert fit["source_sha256"] == sha((HERE / "fit.py").read_bytes())
    assert orbit["source_sha256"] == sha((HERE / "orbit.py").read_bytes())
    assert original["prior_sha256"] == orbit["prior_sha256"] == sha(prior)
    assert fit["closure_sha256"] == sha(payloads["result.json"])
    assert original["spans"] == json.loads(prior)["spans"]
    exact_checks = 0
    for trim in (0, 1):
        maps = maps_from(rows, original["spans"][:8], trim)
        observed = orbit["results"][str(trim)]["component"]
        connected = {observed[0]}
        while True:
            source = set(connected)
            for f in maps:
                for a, b in f.items():
                    if a in source or b in source:
                        connected.update((a, b))
            if connected == source:
                break
        assert connected == set(observed) and len(connected) == 80
        public = orbit["results"][str(trim)]["cases"]
        assert {tuple(map(tuple, moves)) for moves, _ in public} == set(
            itertools.product(((0, 1), (1, 0)), repeat=8))
        for moves, proof in public:
            labels = sorted(proof["clique"])
            assert len(labels) == len(set(labels)) == 5 and set(labels) <= connected
            assert certificate(maps, moves, connected, proof["axis"], labels)
            exact_checks += 1

        # Check the direct geometric seeds without using the rowspace code.
        stutter, bridge = maps[4], maps[2]
        fixed = {x for x, y in stutter.items() if x == y}
        assert len(fixed) == 10 and {13, 47, 49, 19} <= fixed
        assert {bridge[n] for n in (14, 19, 44)} == {13, 47, 49}
        assert {14, 19, 44} <= fixed and bridge[20] == 19 and stutter[26] == 20
        triples = {(13, 47, 49)}
        actions = maps + [{y: x for x, y in f.items()} for f in maps]
        while True:
            extra = {tuple(sorted(f[v] for v in tr)) for f in actions for tr in triples if set(tr) <= set(f)}
            if extra <= triples:
                break
            triples |= extra
        for rec in original["results"][str(trim)]["eight"]:
            assert all(any(set(tr) <= set(line) for line in rec["formal_lines"]) for tr in triples)
    # Independent count of possible 20-point projective-orbit line inventories.
    for size, expected in ((20, [0, 4, 25, 0, 0, 0, 2]), (24, [0, 24, 6, 0, 0, 0, 1])):
        outside = 31 - size
        allowed = []
        for counts in itertools.product(*(range(0, 32, size // gcd(size, 6 - i)) for i in range(7))):
            if sum(counts) == 31 and sum(i * v for i, v in enumerate(counts)) == 6 * outside:
                if sum(i * (i - 1) // 2 * v for i, v in enumerate(counts)) == outside * (outside - 1) // 2:
                    allowed.append(list(counts))
        assert allowed == orbit[f"projective{size}"] == [expected]
    earlier = json.loads(prior)
    for trim in (0, 1):
        core = earlier["results"][str(trim)]["core"]
        assert len(core["clique"]) == 6
        assert all(len(group) > 25 for _, _, group in core["oversized_groups"])
        assert set(core["component"]) <= set(orbit["results"][str(trim)]["component"])
    planted = fit["plant"]["known"]["witness"]
    points = list(map(decode, planted["ranks"]))
    assert len(set(points)) == len(points) == 83
    for f, A, b in zip(fit["plant"]["maps"][:3], planted["matrices"], planted["offsets"]):
        for u, v in f.items():
            x = points[int(u)]
            assert tuple((sum(a * q for a, q in zip(row, x)) + c) % 5 for row, c in zip(A, b)) == points[v]
        assert len({tuple(sum(a * q for a, q in zip(row, x)) % 5 for row in A)
                    for x in itertools.product(range(5), repeat=3)}) == 125
    for u, v in fit["plant"]["maps"][3].items():
        x, y, z = points[int(u)]
        assert ((x + z) % 5, y, z) == points[v]
    audit = {"corpus_sha256": sha(corpus), "code_sha256": sha(Path(__file__).read_bytes()),
             "receipts": {name: sha(data) for name, data in payloads.items()},
             "all_axis_assignments_verified": exact_checks,
             "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print("PASS:", exact_checks, "typed contradictions, line counts and affine positive replay")


if __name__ == "__main__":
    main()
