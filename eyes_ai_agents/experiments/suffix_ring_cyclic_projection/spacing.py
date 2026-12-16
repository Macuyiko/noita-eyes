import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEPENDENCIES = HERE.parent / "suffix_ring_omission_syndrome/result.json"
SOURCES = HERE.parent / "suffix_ring_jump/sources.json"
P = 83


def read(path):
    return json.loads(path.read_bytes())


def corrections(ring, equations):
    q = {c: j for j,c in enumerate(ring)}

    def inside(triple):
        a, b, c = (q[x] for x in triple)
        return int(0 < (b-a) % P < (c-a) % P)

    return [inside(e["left"]) - inside(e["right"]) for e in equations]


def certificates(ring, equations, dependencies):
    rhs = corrections(ring, equations)
    bad = []
    for weights in dependencies:
        lhs = [0] * P
        for e, weight in zip(equations, weights, strict=True):
            a, _, c = e["left"]
            b, _, d = e["right"]
            for symbol, sign in [(a,-1), (c,1), (b,1), (d,-1)]:
                lhs[symbol] += sign * weight
        assert all(x % P == 0 for x in lhs)
        residual = sum(a*b for a,b in zip(rhs, weights, strict=True)) % P
        if residual:
            bad.append(dict(weights=[[i, w] for i,w in enumerate(weights) if w], residual=residual))
    return dict(violated_dependencies=len(bad),
                sparsest=min(bad, key=lambda c:len(c["weights"])) if bad else None)


def main():
    out = HERE / "spacing.json"
    assert not out.exists()
    projection = HERE / "result.json"
    cases = read(projection)["cases"]
    sources = read(SOURCES)
    output = []
    for i, (case, dep) in enumerate(zip(cases, read(DEPENDENCIES)["cases"], strict=True)):
        eqs = dep["equations"]
        basis = dep["policies"][-1]["left_nullspace"]
        detail = certificates(case["ring"], eqs, basis)
        if i < 2:
            known = certificates(sources[i]["ring"], eqs, basis)
            assert known["violated_dependencies"] == 0
            detail["planted_violated_dependencies"] = known["violated_dependencies"]
        output.append(detail)
    files = [projection, DEPENDENCIES, SOURCES, HERE / "SPACING_PLAN.md", Path(__file__).resolve()]
    out.write_text(json.dumps(dict(cases=output,
        hashes={str(p.relative_to(HERE.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}), indent=2))
    print([(c["violated_dependencies"], len(c["sparsest"]["weights"]) if c["sparsest"] else None) for c in output])


if __name__ == "__main__":
    main()
