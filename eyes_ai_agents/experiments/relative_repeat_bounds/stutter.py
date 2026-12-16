"""Explicit arbitrary charts attaining a single disagreement at E1/W1."""

import json

from run import CORPUS, HERE, analyze, code, history, sha


def complete(fixed):
    assert len(set(fixed.values())) == len(fixed)
    ranks = iter(sorted(set(range(83))-set(fixed.values())))
    return [fixed[k] if k in fixed else next(ranks) for k in range(83)]


def projective():
    def step(x):
        if x == 82:
            return 83
        return 2*x*pow(x+1, -1, 83) % 83

    for u in range(2, 82):
        mid = step(u)
        if mid == 83:
            continue
        end = step(mid)
        chain = {0, 1, u, mid, end}
        if len(chain) != 5 or 83 in chain:
            continue
        for v in range(2, 82):
            w = step(v)
            if w not in chain and v not in chain and w not in (83, v):
                return complete({14: 0, 21: 1, 51: u, 26: mid, 20: end, 65: v, 54: w})
    raise AssertionError("No valid fixed-point example")


def main():
    data = json.loads(CORPUS.read_bytes())["full"]
    a, b = data["E1"][34:50], data["W1"][34:50]
    affine = complete({14: 0, 51: 1, 26: 2, 20: 4, 65: 3, 54: 6})
    output = {}
    for n, chart in ((2, affine), (3, projective())):
        proof = analyze(a, b, [chart], n)
        assert proof["bound"] == proof["atlas_min"] == 1
        x, y = history(a, n), history(b, n)
        diff = [t+34 for t in range(proof["warm"], len(a))
                if code(chart, x[t], a[t]) != code(chart, y[t], b[t])]
        assert diff == [36+n]
        output[str(n)] = dict(chart=chart, disagreement=diff, proof=proof)
    payload = dict(cases=output, hashes={str(p.name): sha(p) for p in (CORPUS, HERE/"run.py", HERE/"stutter.py")})
    (HERE/"stutter.json").write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print({k: v["disagreement"] for k, v in output.items()})


if __name__ == "__main__":
    main()
