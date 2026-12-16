import hashlib
import itertools
import json
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def join(vertices, edges):
    adj = defaultdict(set)
    for a,b in edges:
        adj[a].add(b)
        adj[b].add(a)
    pending = set(vertices)
    output = []
    while pending:
        visits = [pending.pop()]
        for a in visits:
            add = adj[a] & pending
            pending -= add
            visits.extend(add)
        output.append(sorted(visits))
    return sorted(output)


@lru_cache(None)
def best(weights):
    all_a, all_b, all_c, all_ab, all_ac, all_bc, full = weights
    result = 0
    for a in range(min(all_a, all_bc)+1):
        for b in range(min(all_b, all_ac)+1):
            for c in range(min(all_c, all_ab)+1):
                pairs = [all_ab-c, all_ac-b, all_bc-a]
                total = sum(pairs)
                score = a+b+c+full+min(all_a-a, all_b-b, all_c-c)
                score += min(total//2, total-max(pairs))
                result = max(result, score)
    return result


def necessary_classes(rows, spans, phases, trim):
    tied = []
    for p,a,q,b,n in spans:
        for k in range(trim, n):
            tied.append((3*rows[p][a+k]+(a+k+phases[p])%3,
                         3*rows[q][b+k]+(b+k+phases[q])%3))
    return join(range(249), tied)


def legal(masks, pairs, target):
    touched = {v for edge in pairs for v in edge}
    groups = join(touched, pairs)
    for phase in (1,2,4):
        loss = sum(sum(bool(masks[i] & phase) for i in group)-any(masks[i] & phase for i in group)
                   for group in groups)
        if sum(bool(m & phase) for m in masks)-loss < target:
            return None
    return {v: min(group) for group in groups for v in group}


def core_is_impossible(args):
    p = args["parts"]
    m = args["masks"]
    core = args["core"]
    assert core["selectors"] == 36
    dom = {code: i for i,g in enumerate(p) for code in g}
    assert [[dom[3*c+t] for t in range(3)] for c in core["eyes"]]
    for name, ids in zip(core["eyes"], core["triples"], strict=True):
        assert sorted(dom[3*name+t] for t in range(3)) == ids
    steps = [list(itertools.combinations(g, 2)) for g in core["triples"]]
    cases = 0
    for chosen in itertools.product(*steps):
        assert legal(m, chosen, 36) is None
        cases += 1
    return cases


def verify_overlap(s):
    masks = s["masks"]
    groups = s["parts"]
    proof = s["overlap"]
    assert proof["selectors"] == 37
    dom = {item: i for i,g in enumerate(groups) for item in g}
    occ = []
    for c in range(83):
        involved = sorted({dom[3*c+t] for t in range(3)})
        if len(involved) == 3 and all(masks[u] & masks[v]
                                      for u,v in itertools.combinations(involved, 2)):
            occ.append([c, involved])
    assert occ == proof["all_pairs_overlap"]
    first, second = (dict(occ)[c] for c in s["short_certificate_eyes"])
    assert not set(first) & set(second) and all(masks[i]&1 for i in first+second)
    assert sum(bool(v&1) for v in masks) == 38
    pool = sorted({pair for _, t in occ for pair in itertools.combinations(t, 2)})
    maximum = 0
    budget = sum(sum(bool(v & p) for v in masks)-37 for p in (1,2,4))
    assert budget == 4
    for n in range(budget+1):
        for group in itertools.combinations(pool, n):
            use = legal(masks, group, 37)
            if use is None:
                continue
            maximum = max(maximum, sum(len({use.get(x,x) for x in g}) < 3 for _,g in occ))
    assert maximum == proof["max_satisfied"] == 5
    return len(occ)-maximum


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    source = HERE.parent / "large_eye_orbits" / "result.json"
    lookup = HERE.parent / "contextual_selector_budget" / "audit.json"
    packet = (HERE / "result.json").read_bytes()
    result = json.loads(packet)
    assert result["corpus_sha256"] == sha(raw)
    assert result["prior_sha256"] == sha(source.read_bytes())
    assert result["lookup_sha256"] == sha(lookup.read_bytes())
    assert result["source_sha256"] == sha((HERE / "check.py").read_bytes())
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    assert json.loads(source.read_bytes())["spans"][:8] == result["spans"]
    active = result["active_panels"]
    assert set(active) == {w[i] for w in result["spans"] for i in (0,2)}
    summary = []
    for run in result["results"]:
        census = set()
        cores = {tuple(c["phases"]): c for c in run["limits36"]}
        other = {tuple(s["phases"]): s for s in run["survivors"]}
        checked_core = conflicts = 0
        for ph, limit, width in run["records"]:
            p = tuple(ph)
            assert p not in census
            census.add(p)
            groups = necessary_classes(rows, result["spans"], dict(zip(active, ph, strict=True)), run["trim"])
            masks = [sum(1 << t for t in {k%3 for k in g}) for g in groups]
            counts = Counter(masks)
            assert best(tuple(counts[t] for t in (1,2,4,3,5,6,7))) == limit
            assert max(max(Counter(k%3 for k in g).values()) for g in groups) == width
            if limit >= 36:
                c = cores.pop(p)
                assert c["parts"] == groups and c["masks"] == masks
                checked_core += core_is_impossible(c)
            if limit >= 37:
                s = other.pop(p)
                assert s["parts"] == groups and s["masks"] == masks
                conflicts = verify_overlap(s)
        assert not cores and not other
        assert census == {(0,*tail) for tail in itertools.product(range(3), repeat=len(active)-1)}
        values = dict(trim=run["trim"], phase_choices=len(census),
                      physical_offsets=len(census)*3**(len(rows)-len(active)),
                      independent_short_core_cases=checked_core, required_third_meanings_at37=conflicts,
                      max_before_meaning_cap=max(c for _,c,_ in run["records"]),
                      phase_width_lower=min(w for _,_,w in run["records"]))
        summary.append(values)
        print(values)
    audit = dict(status="PASS", result_sha256=sha(packet), source_sha256=sha(Path(__file__).read_bytes()),
                 policies=summary)
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
