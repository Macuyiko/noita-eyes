from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from


def solve(rows):
    pivots = {}
    for i, (word, rhs) in enumerate(rows):
        certificate = 1 << i
        while word:
            top = word.bit_length() - 1
            if top not in pivots:
                pivots[top] = word, rhs, certificate
                break
            other, value, proof = pivots[top]
            word ^= other
            rhs ^= value
            certificate ^= proof
        else:
            if rhs:
                return dict(status="UNSAT", rank=len(pivots),
                            certificate=[i for i in range(certificate.bit_length()) if certificate >> i & 1])
    answer = 0
    for i, (row, bit, _) in sorted(pivots.items()):
        if (row & answer).bit_count() % 2 != bit:
            answer |= 1 << i
    return dict(status="SAT", rank=len(pivots),
                coefficients=[i for i in range(answer.bit_length()) if answer >> i & 1])


def feature(key, degree, indices):
    active = [(i, value) for i, value in enumerate(key) if value]
    result = 0
    for k in range(degree + 1):
        for term in combinations(active, k):
            index = indices.setdefault(term, len(indices))
            result |= 1 << index
    return result


def main():
    assert solve([(3, 1), (2, 0), (1, 0)])["status"] == "UNSAT"
    assert solve([(3, 1), (2, 0)])["coefficients"] == [0]
    files = ["data/corpus.json", "experiments/seam_slot_feedback/result.json",
             "experiments/destination_context_projection/result.json"]
    corpus, prior, projection = [json.loads((ROOT / p).read_bytes()) for p in files]
    full = corpus["full"]
    assert sum(map(len, full.values())) == 1036
    states = {(n, t): i for i, (n, t) in enumerate(
        (n, t) for n in corpus["names"] for t in range(1, len(full[n]) + 1))}
    results = {}
    for name, branches in prior["results"].items():
        results[name] = []
        for branch, known in zip(branches, projection["results"][name], strict=True):
            root = roots_from(branch["forward"]["trace"] + branch["inverse"]["trace"],
                              83 * len(states) + 2)
            keys = defaultdict(set)
            for n, t in states:
                if t < len(full[n]):
                    x, y = full[n][t - 1:t + 1]
                    key = tuple(v // place % 5 for v in (x, y) for place in (25, 5, 1))
                    keys[root(83 * states[n, t + 1] + y)].add(key)
            pairs = []
            for group in keys.values():
                ordered = sorted(group)
                pairs.extend((ordered[0], key, 0) for key in ordered[1:])
            pairs.extend((min(keys[a]), min(keys[b]), 1) for a, b in known["edges"])
            degrees = []
            for degree in range(7):
                indices = {}
                equations = [(feature(a, degree, indices) ^ feature(b, degree, indices), bit)
                             for a, b, bit in pairs]
                result = solve(equations)
                degrees.append(dict(degree=degree, features=list(indices), **result))
            assert degrees[6]["status"] == "SAT"
            results[name].append(dict(pairs=pairs, degrees=degrees))
            print(name, [(d["degree"], d["status"], d["rank"]) for d in degrees])
    files += ["experiments/destination_xor/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=results)) + "\n")


if __name__ == "__main__":
    main()
