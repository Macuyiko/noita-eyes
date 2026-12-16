"""Verify common-stride history bounds by minimum independent-set covers."""

import hashlib
import json
from functools import cache
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


@cache
def independent_cover(conflicts):
    independent = [True]+[False]*511
    for m in range(1,512):
        first = m&-m
        remaining = m^first
        independent[m] = independent[remaining] and not (conflicts[first.bit_length()-1]&remaining)
    depth = [0]+[9]*511
    for m in range(1,512):
        if independent[m]:
            depth[m] = 1
            continue
        first = m&-m
        options = (m^first)&~conflicts[first.bit_length()-1]
        p = options
        while True:
            component = first|p
            if independent[component]:
                depth[m] = min(depth[m],1+depth[m^component])
            if p == 0:
                break
            p = (p-1)&options
    return depth[-1]


def lookup(bounds,position):
    return next(k for t,k in bounds[::-1] if t <= position)


def main():
    result = (HERE/"combined.json").read_bytes()
    combined = json.loads(result)
    for path,h in combined["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == h
    raw = json.loads((ROOT/"data/corpus.json").read_bytes())
    names = raw["names"]
    pairs = list(combinations(range(len(names)),2))
    declared = json.loads((HERE.parent/"r3_shape_divergence/graph.json").read_bytes())
    old = {(i,j):t for i,j,t,*_ in declared["edges"]}
    assert old.keys() == set(pairs)
    runs = json.loads((HERE/"result.json").read_bytes())["target"]
    total = 0
    for width,prior in runs.items():
        report = combined["combined"][width]
        n_strict = 0
        for t in range(1,104):
            baseline = lookup(combined["base"],t)
            assert baseline == max((r["histories"] for r in declared["timeline"] if r["raw"] <= t),default=1)
            counts = []
            for stride,curve in report["by_stride"].items():
                conflicts = [0]*len(names)
                for i,j in pairs:
                    a,b = names[i],names[j]
                    segment = prior[f"{a}-{b}"][stride]["horizon"]
                    if t >= old[i,j] or segment < min(t,len(raw["full"][a])-1,len(raw["full"][b])-1):
                        conflicts[i] |= 1<<j
                        conflicts[j] |= 1<<i
                value = independent_cover(tuple(conflicts))
                assert value == lookup(curve,t)
                counts.append(value)
                total += 1
            assert min(counts) == lookup(report["weakest"],t)
            n_strict += min(counts) > baseline
        assert n_strict == report["strict"]
    note = dict(status="PASS",result_sha256=sha(result),code_sha256=sha(Path(__file__).read_bytes()),
                colored_graphs=total,distinct_graphs=independent_cover.cache_info().currsize)
    (HERE/"combine_audit.json").write_text(json.dumps(note,indent=2),encoding="utf-8")
    print(note)


if __name__ == "__main__":
    main()
