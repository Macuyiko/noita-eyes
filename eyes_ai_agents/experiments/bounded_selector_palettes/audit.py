import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def connected(vertices, edges):
    lookup = defaultdict(set)
    for a, b in edges:
        lookup[a].add(b)
        lookup[b].add(a)
    pending = set(vertices)
    while pending:
        group = [pending.pop()]
        for a in group:
            fresh = lookup[a] & pending
            group.extend(fresh)
            pending.difference_update(fresh)
        yield frozenset(group)


def bitkey(group):
    return sum(1 << c for c in group)


def independent_refutation(groups, width):
    visited = set()
    leaves = 0

    def check(items):
        nonlocal leaves
        choices = frozenset(items)
        if choices in visited:
            return
        visited.add(choices)
        best = None
        selected = None
        incidence = {c: [] for c in range(83)}
        for a in sorted(items, key=bitkey):
            for c in a:
                incidence[c].append(a)
        for left in incidence.values():
            if len(left) < 3:
                continue
            for cubes in itertools.combinations(left, 3):
                variations = [(a,b,a|b) for a,b in itertools.combinations(cubes, 2)
                              if len(a|b) <= width]
                if not variations:
                    leaves += 1
                    return
                quality = (len(variations), -max(len(g) for _,_,g in variations))
                if best is None or quality < best:
                    best = quality
                    selected = variations
        assert selected is not None, "A palette cover survived the published contradiction"
        for a,b,ab in selected:
            updated = {g for g in choices if g != a and g != b and not g <= ab}
            if not any(ab <= g for g in updated):
                updated.add(ab)
            check(updated)

    check(groups)
    return len(visited), leaves


def review_cover(spec, requirement, cap, use_all):
    cover = [set(group) for group in spec]
    assert all(1 <= len(g) <= cap for g in cover)
    assert all(any(need <= g for g in cover) for need in requirement)
    c = Counter(x for group in cover for x in group)
    assert set(c) == set(range(83)) and max(c.values()) <= 2
    if use_all:
        assert len(cover) == 37 and min(map(len, cover)) >= 2
    return cover


def main():
    base = (HERE / "result.json").read_bytes()
    primary = json.loads(base)
    raw = (ROOT / "data/corpus.json").read_bytes()
    spans = (HERE.parent / "large_eye_orbits" / "result.json").read_bytes()
    assert primary["spans"] == json.loads(spans)["spans"][:8]
    assert primary["prior_sha256"] == sha(spans) and primary["corpus_sha256"] == sha(raw)
    assert primary["source_sha256"] == sha((HERE / "run.py").read_bytes())
    side = (HERE / "bipartitions.json").read_bytes()
    alternate = json.loads(side)
    other = (HERE / "packing.json").read_bytes()
    packing = json.loads(other)
    development = (HERE / "backbone.json").read_bytes()
    backbone = json.loads(development)
    assert alternate["prior_sha256"] == packing["prior_sha256"] == sha(base)
    assert backbone["prior_sha256"] == sha(base)
    assert alternate["source_sha256"] == sha((HERE / "bipartitions.py").read_bytes())
    assert packing["source_sha256"] == sha((HERE / "packing.py").read_bytes())
    assert backbone["source_sha256"] == sha((HERE / "backbone.py").read_bytes())
    assert backbone["assignment_source_sha256"] == packing["source_sha256"]
    rows = json.loads(raw)["full"]
    values = {(p,i): c for p,row in rows.items() for i,c in enumerate(row)}
    assert len(values) == 1036
    audit = []
    for c, additional, native, core in zip(primary["tests"], alternate["trials"], packing["tests"],
                                           backbone["cases"], strict=True):
        trim = c["trim"]
        assert additional["trim"] == native["trim"] == core["trim"] == trim
        pairs = [((p,a+i),(q,b+i)) for p,a,q,b,n in primary["spans"] for i in range(trim,n)]
        found = set(connected(values, pairs))
        groups = [frozenset(tuple(x) for x in g) for g in c["groups"]]
        assert found == set(groups)
        required = [frozenset(values[x] for x in part) for part in groups]
        distinct = set(required)
        maximal = {s for s in distinct if not any(s < t for t in distinct)}
        assert maximal == {frozenset(g) for g in c["maximal"]}
        max_local = 0
        for x in range(83):
            members = [g for g in maximal if x in g]
            local = min(max(len(set().union(*(members[i] for i,b in enumerate(bits) if b==z)))
                            for z in (0,1)) for bits in itertools.product((0,1), repeat=len(members)))
            assert local == c["local_bounds"][x]
            max_local = max(max_local, local)
        closed = max(a["width"] for a in c["attempts"] if a["status"] == "UNSAT")
        independent = independent_refutation(maximal, closed)
        assert independent[1]
        relaxed = []
        for case in itertools.chain(c["attempts"], additional["outcomes"]):
            if case.get("cover") is not None:
                review_cover(case["cover"], required, case["width"], False)
                relaxed.append(case["width"])
        witnesses = []
        for candidate in itertools.chain(c["attempts"], additional["outcomes"], native["outcomes"], core["trials"]):
            if "tag" in candidate:
                path = (HERE / (candidate["tag"]+".log")).read_bytes()
                assert candidate["log_sha256"] == sha(path)
                assert candidate["search_started"] == (b"Starting search at" in path)
            if candidate.get("full37") is not None:
                data = candidate["full37"]
                palettes = review_cover(data["palettes"], required, candidate["width"], True)
                assignment = data["assignment"]
            elif candidate.get("assignment") is not None:
                saved = candidate["cover"] if "cover" in candidate else candidate["palettes"]
                palettes = review_cover(saved, required, candidate["width"], True)
                assignment = candidate["assignment"]
            else:
                continue
            assert set(assignment) == set(range(37))
            assert all(need <= palettes[p] for need,p in zip(required, assignment, strict=True))
            witnesses.append(candidate["width"])
        details = dict(trim=trim, local_lower=max_local, certified_lower=closed+1,
                       checked_states=independent[0], checked_leaves=independent[1],
                       relaxed_upper=min(relaxed), all37_upper=min(witnesses) if witnesses else None)
        audit.append(details)
        print(details, flush=True)
    packet = dict(status="PASS", result_sha256=sha(base), alternate_sha256=sha(side),
                  packing_sha256=sha(other), backbone_sha256=sha(development),
                  source_sha256=sha(Path(__file__).read_bytes()), cases=audit)
    (HERE / "audit.json").write_text(json.dumps(packet, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
