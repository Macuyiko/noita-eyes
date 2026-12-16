import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def collect(rows,ties):
    words = {(p,t):tuple(row[t-2:t+1]) for p,row in rows.items() for t in range(3,len(row))}
    mids = defaultdict(set)
    words_by_chord = defaultdict(set)
    adj = defaultdict(set)
    def chord(w):
        return tuple(sorted((w[0],w[2])))
    for a,b,c in words.values():
        if a==c:
            continue
        mids[a,c].add(b)
        words_by_chord[chord((a,b,c))].add((a,b,c))
        adj[chord((a,b,c))]
    eqs = []
    for t in ties:
        w,v = (words[tuple(c)] for c in t["cells"])
        assert (w[0]==w[2])==(v[0]==v[2])
        if w[0]!=w[2]:
            eqs.append((w,v))
            adj[chord(w)].add(chord(v))
            adj[chord(v)].add(chord(w))
    eligible = sorted((a,next(iter(bs)),b) for (a,b),bs in mids.items() if len(bs)==1)
    remaining = set(adj)
    components = []
    while remaining:
        start = min(remaining)
        group = {start}
        fringe = [start]
        while fringe:
            for v in adj[fringe.pop()]:
                if v not in group:
                    group.add(v)
                    fringe.append(v)
        remaining -= group
        words_c = sorted(set.union(*(words_by_chord[g] for g in group)))
        eq_c = [(w,v) for w,v in eqs if chord(w) in group]
        components.append((start,words_c,eq_c))
    return eligible,components


def enumerate_component(start,words,eqs,eligible):
    ids = {w:i for i,w in enumerate(eligible)}
    flags = [ids[w] for w in words if w in ids]
    assert len(flags)<=12
    matches = []

    def part(word, selected):
        a,_,c = word
        return tuple(sorted((a,c))), 41*int(a>c)-int(ids.get(word) in selected)

    for on in itertools.product((0,1),repeat=len(flags)):
        selected = {i for i,use in zip(flags,on,strict=True) if use}
        midpoints = dict()
        for i in selected:
            a,b,c = eligible[i]
            key = tuple(sorted((a,c)))
            midpoints.setdefault(key,set()).add(b)
        if any(len(b)>1 for b in midpoints.values()):
            continue
        phase = {start:0}
        edges = [(part(w,selected),part(v,selected)) for w,v in eqs]
        while len(phase) < len({part(w,selected)[0] for w in words}):
            count = len(phase)
            for (a,s),(b,t) in edges:
                if a in phase:
                    phase.setdefault(b,(phase[a]+s-t)%82)
                if b in phase:
                    phase.setdefault(a,(phase[b]+t-s)%82)
            assert len(phase)>count
        if any((phase[a]+s-phase[b]-t)%82 for (a,s),(b,t) in edges):
            continue
        available = {(phase[x]+s)%82 for x,s in (part(w,selected) for w in words)}
        if any((x+1)%82 in available for x in available):
            continue
        matches.append(sorted(selected))
    return flags,matches


def main():
    path = HERE/"result.json"
    record = read(path)
    for rel,digest in record["hashes"].items():
        assert sha((ROOT/rel).read_bytes())==digest
    src = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    assert [sha(bytes(s["ring"])) for s in src]==record["key_hashes"]
    datasets = [p["rows"] for p in src]+[read(ROOT/"data/corpus.json")["full"]]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    audited = []
    for i,(rows,case) in enumerate(zip(datasets,record["cases"],strict=True)):
        eligible,components = collect(rows,ties)
        assert [list(w) for w in eligible]==case["candidates"]
        blocked = set()
        tables = []
        cycles = max_component = 0
        tied = set(case["tied"])
        for start,words,eqs in components:
            flags,matches = enumerate_component(start,words,eqs,eligible)
            assert matches and [] in matches
            size = len({tuple(sorted((w[0],w[2]))) for w in words})
            cycles += len(eqs)-size+1
            max_component = max(max_component,size)
            seen_on = set(itertools.chain.from_iterable(matches))
            blocked.update((set(flags)-seen_on)&tied)
            if not eqs:
                continue
            active = set(flags)&tied
            masks = sorted(set(tuple(sorted(active&set(m))) for m in matches))
            if len(masks) < 2**len(active):
                tables.append(dict(flags=sorted(active),masks=masks))
        assert cycles==case["cycles"] and max_component==case["max_component"]
        assert sorted(blocked)==case["excluded"] and not case["unknown"]
        assert case["status"]=="OPTIMAL" and case["min_witness"]==[]
        audited.append(dict(excluded_modes=[eligible[k] for k in sorted(blocked)],tables=tables,
                            components=len(components),cycles=cycles,max_component=max_component))
    out = dict(status="PASS",cases=audited,result_sha256=sha(path.read_bytes()),
               checker_sha256=sha(Path(__file__).read_bytes()))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print([(len(a["excluded_modes"]),len(a["tables"])) for a in audited])


if __name__=="__main__":
    main()
