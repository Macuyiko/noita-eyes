"""Replay the eight-cell landing-slot contradiction using all masks."""

import hashlib
import json
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"r3_reset_segments"))
from audit import inject


def sha(data):
    return hashlib.sha256(data).hexdigest()


def literal(cols,s,d):
    options = []
    for pattern in product((False,True),repeat=len(cols)):
        if any(f and len(c) > 1 for f,c in zip(pattern,cols,strict=True)):
            continue
        domains = {}
        order = list(range(83))
        for mark,eyes in zip(pattern,cols,strict=True):
            allowed = {order[0]} if mark else set(order[1:27])
            for c in eyes:
                domains[c] = domains.get(c,set(order))&allowed
            if not inject(domains):
                break
            if mark:
                domains = {next(iter(eyes)):{d}}
                order = list(range(83))
            else:
                order = order[s:]+order[:s]
        else:
            options.append([32+i for i,f in enumerate(pattern) if f])
    return options


def main():
    corpus_path = ROOT/"data/corpus.json"
    raw = corpus_path.read_bytes()
    rows = json.loads(raw)["full"]
    cols = [set(v) for v in zip(rows["E4"][32:40],rows["E5"][32:40],strict=True)]
    assert {i+32 for i,c in enumerate(cols) if len(c) == 1} == {35,38,39}
    assert cols[0]&cols[4] == {79}
    assert cols[3] == cols[7] == {54} and cols[6] == {48}
    proof = {}
    for s in range(29,36):
        d = 2*s
        normal = set(range(1,27))
        assert not normal & {(u+4*s)%83 for u in normal}
        assert d-2*s == 0 and (d-3*s)%83 not in range(27)
        assert literal(cols[:7],s,d) == [[35]]
        assert literal(cols,s,d) == []
        allowed = [d for d in range(27,83) if literal(cols,s,d)]
        assert d not in allowed
        proof[s] = dict(landing=d,viable_through_38=[[35]],viable_through_39=[],
                        viable_other_landings=allowed)
    result = dict(status="PASS",interval=[32,40],output_sets=[sorted(c) for c in cols],proof=proof,
                  corpus_sha256=sha(raw),audit_code_sha256=sha(Path(__file__).read_bytes()))
    (HERE/"certificate.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("verified",[(s,len(r["viable_other_landings"])) for s,r in proof.items()])


if __name__ == "__main__":
    main()
