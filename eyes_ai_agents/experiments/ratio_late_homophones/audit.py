"""Recompute every profiled bound with literal ratio and graph traversal."""

import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
INVERSE = [0]+[next(b for b in range(1,P) if a*b%P == 1) for a in range(1,P)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def expand(rules, anchors):
    values = dict(anchors)
    while True:
        n = len(values)
        for u,v,a,b in rules:
            if u in values:
                r = (a*values[u]+b)%P
                assert values.setdefault(v,r) == r
            if v in values:
                r = (values[v]-b)*INVERSE[a]%P
                assert values.setdefault(u,r) == r
        if len(values) == n:
            return values


def physical_templates(rows, previous, reported):
    lead = rows["W1"][34:57]
    axes = [list(zip(lead,rows[p][s:s+23],strict=True)) for p,s in (("W1",64),("E2",39),("E2",74))]
    axes.append(list(zip(rows["E1"][34:38],rows["W1"][34:38],strict=True)))
    rebuilt = set()
    for i,r in enumerate(previous["records"]):
        if not r[7]:
            continue
        rules = [(u,v,r[k],r[k+4] if k < 3 else 0) for k,edges in enumerate(axes) for u,v in sorted(set(edges))]
        base = expand(rules,{14:0,51:1})
        assert len(base) == 47
        first,second = [[expand(rules,{s:x}) for x in range(P) if x not in base.values()] for s in (3,11)]
        local = [base|a|b for a in first for b in second if len(set((base|a|b).values())) == 58]
        assert len(local) == r[7]
        rebuilt.update((i,tuple(q.get(x,-1) for x in range(P))) for q in local)
    assert rebuilt == {(x["prior_index"],tuple(x["chart"])) for x in reported}


def tables(rows):
    cells = {p:[tuple(row[i-2:i+1]) for i in range(4,len(row))] for p,row in rows.items()}
    lookup = {(p,t+4):abc for p,items in cells.items() for t,abc in enumerate(items)}
    s = [[["E1",38],["W1",38]]]
    pre = [[["W4",36+i],["E5",35+i]] for i in range(31)]
    triangle = [[["E4",70+i],[p,z+i]] for p,z in (("W4",73),("E5",71)) for i in range(28)]
    policies = {"stutter":s,"pre":s+pre,"triangle":s+triangle,"all":s+pre+triangle}
    return cells,lookup,policies


def canonical(q, lookup):
    ids = {}
    for a,b,c in lookup:
        if a == c:
            k = 82
        elif min(q[a],q[b],q[c]) < 0:
            k = (a,b,c)
        else:
            k = (q[c]-q[b])*INVERSE[(q[b]-q[a])%P]%P
        ids[(a,b,c)] = k
    return ids


def metrics(ids, edges, rows):
    adj = defaultdict(set)
    for a,b in edges:
        a,b = ids[a],ids[b]
        adj[a].add(b)
        adj[b].add(a)
    touched = {}
    for start in adj:
        if start in touched:
            continue
        stack = [start]
        while stack:
            a = stack.pop()
            if a not in touched:
                touched[a] = start
                stack.extend(adj[a]-touched.keys())
    active = Counter(touched.get(i,i) for i in range(1,P))
    seqs = [[touched.get(ids[t],ids[t]) for t in row] for row in rows]
    used = Counter(x for row in seqs for x in row)
    run = max(sum(1 for _ in g) for row in seqs for _,g in groupby(row))
    return [len(active),run,max(used.values()),max(active.values())],len(used)


def control_cases(ids, rows):
    representatives = {}
    for t,r in ids.items():
        representatives.setdefault(r,t)
    assert len(representatives) == 82
    out = 0
    for n in (37,41,61):
        groups = [[r for r in sorted(representatives) if r%n == j] for j in range(n)]
        ties = [(representatives[g[0]],representatives[v]) for g in groups if g for v in g[1:]]
        assert metrics(ids,ties,rows)[0][0] == n
        assert metrics(ids,ties+[(representatives[groups[0][0]],representatives[groups[1][0]])],rows)[0][0] == n-1
        out += 2
    return out


def main():
    raw = (HERE/"result.json").read_bytes()
    chosen = (HERE/"search.json").read_bytes()
    original,search = json.loads(raw),json.loads(chosen)
    assert search["source_sha256"] == sha(raw) and search["proposals"] == 30_000
    for path,h in original["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == h
    for path,h in search["hashes"].items():
        assert sha((HERE/path).read_bytes()) == h
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = {p:corpus["full"][p] for p in corpus["names"]}
    assert sum(map(len,rows.values())) == 1036
    previous = json.loads((HERE.parent/"relative_joint_exhaustive/result.json").read_bytes())
    physical_templates(rows,previous,original["keys"])
    cells,lookup,ties = tables(rows)
    assert ties == original["ties"]
    edges = {p:[(lookup[tuple(a)],lookup[tuple(b)]) for a,b in d] for p,d in ties.items()}
    all_triples = set(lookup.values())
    assert original["n_triples"] == len(all_triples) and original["n_positions"] == len(lookup) == 1000
    partial_count = sample_count = tuned_count = controls = 0
    optimization = []
    for i,(item,runs) in enumerate(zip(original["keys"],search["samples"],strict=True)):
        partial = item["chart"]
        symbolic = canonical(partial,all_triples)
        for p,e in edges.items():
            assert metrics(symbolic,e,cells.values())[0] == item["partial"][p]
            partial_count += 1
        for j,prior in enumerate(item["omitted"],1):
            t = edges["all"]
            assert metrics(symbolic,t[:j]+t[j+1:],cells.values())[0] == prior
            partial_count += 1
        free = sorted(set(range(P))-set(partial))
        rng = random.Random(115100+i)
        winner = None
        assert len(item["sample"]) == 32
        for expected in item["sample"]:
            values = iter(rng.sample(free,len(free)))
            got = [x if x >= 0 else next(values) for x in partial]
            assert metrics(canonical(got,all_triples),edges["all"],cells.values())[0] == expected
            key = (expected[0],-expected[3],-expected[1],-expected[2])
            if winner is None or key > winner[0]:
                winner = (key,got)
            sample_count += 1
        assert winner[1] == item["best"]["chart"]
        assert item["best"]["sha256"] == sha(bytes(winner[1]))
        assert len(runs) == 2
        for r in runs:
            q = r["chart"]
            assert sorted(q) == list(range(P)) and all(x < 0 or x == y for x,y in zip(partial,q,strict=True))
            assert sha(bytes(q)) == r["chart_sha256"]
            ids = canonical(q,all_triples)
            stats,observed = metrics(ids,edges["all"],cells.values())
            assert stats == r["profile"] and 20*stats[0]-stats[3] == r["scores"][1]
            assert stats[0] <= item["partial"]["all"][0]
            optimization.append(dict(sha256=r["chart_sha256"],stats=stats,observed_meanings=observed))
            tuned_count += 1
            if controls == 0 and len(set(ids.values())) == 82:
                controls = control_cases(ids,cells.values())
    assert controls == 6
    best = max(optimization,key=lambda r:20*r["stats"][0]-r["stats"][3])
    admitted = [r for r in optimization if r["observed_meanings"] >= 37]
    result = dict(status="PASS",result_sha256=sha(raw),search_sha256=sha(chosen),code_sha256=sha(Path(__file__).read_bytes()),
                  partial_profiles=partial_count,random_replays=sample_count,tuned_replays=tuned_count,
                  controls=controls,best=best,ge37=len(admitted),
                  ge37_minima=[min(r["stats"][i] for r in admitted) for i in range(1,4)],
                  optimized=optimization)
    (HERE/"audit.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")
    print(partial_count,sample_count,tuned_count,best,len(admitted),result["ge37_minima"],flush=True)


if __name__ == "__main__":
    main()
