"""Independently replay the searched code partitions without the annealer."""

import hashlib
import json
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"ratio_late_homophones"
P = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def tie_sets():
    stutter = [(("E1",38),("W1",38))]
    first = [(("W4",36+d),("E5",35+d)) for d in range(31)]
    last = [(("E4",70+d),(p,s+d)) for p,s in (("W4",73),("E5",71)) for d in range(28)]
    return stutter+first+last


def replay(rows, chart, ties, warm=4):
    raw = {}
    for name,row in rows.items():
        q = [chart[a] for a in row]
        raw[name] = {i:(q[i]-q[i-1])*pow((q[i-1]-q[i-2])%P,-1,P)%P for i in range(warm,len(q))}
    adj = defaultdict(set)
    for (a,x),(b,y) in ties:
        r,s = raw[a][x],raw[b][y]
        adj[r].add(s)
        adj[s].add(r)
    meaning = {}
    for r in range(1,P):
        if r in meaning:
            continue
        active = [r]
        while active:
            a=active.pop()
            if a not in meaning:
                meaning[a] = r
                active.extend(adj[a]-meaning.keys())
    counts = Counter()
    longest = [0,None,None,None]
    for p,row in raw.items():
        groups = [meaning[a] for a in row.values()]
        counts.update(groups)
        cursor = warm
        for _,batch in groupby(groups):
            n = sum(1 for _ in batch)
            if n > longest[0]:
                longest = [n,p,cursor,cursor+n]
            cursor += n
    return [len(counts),max(counts.values()),longest[0]],longest


def main():
    raw = (HERE/"result.json").read_bytes()
    result = json.loads(raw)
    for path,digest in result["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == digest
    assert result["proposals"] == 20_000 and result["minimum"] == 37
    data = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = {p:data["full"][p] for p in data["names"]}
    assert sum(map(len,rows.values())) == 1036
    partials = json.loads((PRIOR/"result.json").read_bytes())["keys"]
    baseline = json.loads((PRIOR/"search.json").read_bytes())["samples"]
    ties = tie_sets()
    assert len(ties) == 88
    starts = []
    champions = [[],[]]
    for i,(partial,pair,tests) in enumerate(zip(partials,baseline,result["results"],strict=True)):
        assert len(pair) == len(tests) == 2
        for j,(base,trial) in enumerate(zip(pair,tests,strict=True)):
            before,_ = replay(rows,base["chart"],ties)
            trace = trial["trace"]
            assert before == trace[:3] and 0 <= trace[-1] <= result["proposals"]
            starts.append(before)
            if trial["chart"] is None:
                assert before[0] < 37 and trace[3:6] == [-1]*3
                continue
            chart = trial["chart"]
            assert sorted(chart) == list(range(P))
            assert sum(x < 0 for x in partial["chart"]) == 25
            assert all(x < 0 or x == y for x,y in zip(partial["chart"],chart,strict=True))
            assert sha(bytes(chart)) == trial["chart_sha256"]
            after,location = replay(rows,chart,ties)
            assert after == trace[3:6] and after[0] >= 37
            compare = lambda r: (r[1+j],r[2-j],-r[0])
            if before[0] >= 37:
                assert compare(after) <= compare(before)
            champions[j].append(dict(placement=i,chart_sha256=trial["chart_sha256"],metrics=after,longest=location))
    all_starts = [m for m in starts if m[0] >= 37]
    assert len(all_starts) == 155
    assert min(m[1] for m in all_starts) == 481 and min(m[2] for m in all_starts) == 15
    winners = [min(champions[j],key=lambda r:(r["metrics"][1+j],r["metrics"][2-j],-r["metrics"][0]))
               for j in range(2)]
    candidates = sorted({(r["metrics"][1],r["metrics"][2]) for c in champions for r in c})
    frontier = []
    best = 1001
    for largest,longest in candidates:
        if longest < best:
            frontier.append([largest,longest])
            best = longest
    receipt = dict(status="PASS",result_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
                   checked_starts=len(starts),checked_completions=list(map(len,champions)),
                   baseline_feasible=len(all_starts),winners=winners,frontier=frontier)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt,flush=True)


if __name__ == "__main__":
    main()
