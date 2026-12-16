import hashlib
import itertools
import json
import time
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
SOURCES = HERE.parent / "suffix_ring_landing_skip/sources.json"
TIES = HERE.parent / "suffix_ring_all_inside/result.json"
RECENT = HERE.parent / "landing_skip_permutation_coloring"


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def neighbors(rows):
    return [frozenset(a for a,row in enumerate(rows) if b in row) for b in range(len(rows))]


def invariant(rows, incoming, a):
    return (int(a in rows[a]), len(rows[a]), len(incoming[a]), len(rows[a] & incoming[a]),
            sum(len(rows[b] & incoming[a]) for b in rows[a]))


def rooted(rows, incoming, signatures, roots):
    def numbers(keys):
        ordered = {key:i for i,key in enumerate(sorted(set(keys)))}
        return tuple(ordered[key] for key in keys)

    anchors = {a:i+1 for i,a in enumerate(roots)}
    colors = numbers([(*feature, anchors.get(a,0)) for a,feature in enumerate(signatures)])
    for _ in rows:
        next_colors = numbers([(colors[a],
                                tuple(sorted(colors[b] for b in rows[a])),
                                tuple(sorted(colors[b] for b in incoming[a])))
                               for a in range(len(rows))])
        if next_colors == colors:
            return colors
        colors = next_colors
    raise AssertionError("refinement did not stabilize")


def is_auto(rows, mapping):
    return all({mapping[b] for b in row} == rows[mapping[a]] for a,row in enumerate(rows))


def all_if_discrete(rows, incoming, signatures):
    order = rooted(rows,incoming,signatures,(0,))
    if len(set(order)) < len(rows):
        return None
    found = []
    for a in range(len(rows)):
        trial = rooted(rows,incoming,signatures,(a,))
        if len(set(trial)) != len(rows):
            continue
        coord = {k:b for b,k in enumerate(trial)}
        mapping = tuple(coord[k] for k in order)
        if mapping[0] == a and is_auto(rows,mapping):
            found.append(mapping)
    return found


def from_two_roots(rows,incoming,signatures):
    order = rooted(rows,incoming,signatures,(0,1))
    if len(set(order)) < len(rows):
        return None
    found = []
    for a in range(len(rows)):
        if a == 1:
            continue
        trial = rooted(rows,incoming,signatures,(1,a))
        if len(set(trial)) != len(rows):
            continue
        coords = {k:b for b,k in enumerate(trial)}
        mapping = tuple(coords[k] for k in order)
        if mapping[:2] == (1,a) and is_auto(rows,mapping):
            found.append(mapping)
    return found


def orbit(mapping):
    seq = [0]
    while mapping[seq[-1]] != 0:
        seq.append(mapping[seq[-1]])
    return seq


def detect(rows, full=False):
    incoming = neighbors(rows)
    signatures = [invariant(rows,incoming,a) for a in range(len(rows))]
    counts = sorted(Counter(signatures).items())
    if len(counts) > 1 and not full:
        a = next(j for j,feature in enumerate(signatures) if feature != signatures[0])
        return dict(verdict="NONTRANSITIVE_INVARIANT", histogram=counts, distinct_at=[0,a])
    autos = all_if_discrete(rows,incoming,signatures)
    two_roots = autos is None
    if two_roots:
        autos = from_two_roots(rows,incoming,signatures)
        if autos is None:
            return dict(verdict="UNRESOLVED", histogram=counts)
    cycles = [orbit(p) for p in autos]
    cycles = [seq for seq in cycles if len(seq) == len(rows)]
    return dict(verdict="CYCLIC" if cycles else "NO_CYCLE_EXACT", histogram=counts,
                cycles=cycles, autos=autos, two_roots=two_roots)


def switch(rows):
    for a,b in itertools.combinations(range(len(rows)),2):
        for x in sorted(rows[a]-rows[b]):
            for y in sorted(rows[b]-rows[a]):
                if len({a,b,x,y}) == 4:
                    out = rows.copy()
                    out[a] = (rows[a]-{x}) | {y}
                    out[b] = (rows[b]-{y}) | {x}
                    return out,[a,b,x,y]
    raise AssertionError("no loop-preserving switch")


def from_ring(ring, codes):
    return [frozenset(ring[(ring.index(a)+k)%len(ring)] for k in codes)
            for a in range(len(ring))]


def derive(rows, ring):
    n = len(rows)
    inv = {a:i for i,a in enumerate(ring)}
    offsets = sorted(inv[b] for b in rows[0])
    maps = [tuple(ring[(inv[a]+u)%n] for a in range(n)) for u in offsets]
    assert all({p[a] for p in maps} == rows[a] for a in range(n))
    return offsets, maps


def verify_book(rows, mappings, data, ties):
    n = len(rows)
    assert all(sorted(x) == list(range(n)) for x in mappings)
    lookup = {}
    for a,b in itertools.permutations(range(n),2):
        for index,f in enumerate(mappings):
            c = f[b] if f[a] == b else f[a]
            assert c != b and (a,b,c) not in lookup
            lookup[a,b,c] = index
    inputs = {(p,i):lookup[tuple(row[i-2:i+1])] for p,row in data.items()
              for i in range(3,len(row))}
    assert all(inputs[tuple(l)] == inputs[tuple(r)] for l,r in (x["cells"] for x in ties))
    assert sum(map(len,data.values())) == 1036 and len(inputs) == 1009 and len(ties) == 93
    return dict(states=len(lookup), emissions=len(inputs), ties=len(ties),
                book_sha256=sha(bytes(y for x in sorted(mappings) for y in x)))


def small():
    count = two_anchor_count = invariant_fails = 0
    for n, graphs in [(3, range(512)), (5, (0, 1, 1082401, 22369621, 33554431))]:
        perms = tuple(itertools.permutations(range(n)))
        for mask in graphs:
            rows = [frozenset(b for b in range(n) if mask & (1 << (a*n+b))) for a in range(n)]
            truth = {p for p in perms if is_auto(rows,p)}
            found = detect(rows)
            if found["verdict"] == "NONTRANSITIVE_INVARIANT":
                assert not any(len(orbit(p)) == n for p in truth)
                invariant_fails += 1
            exhaustive = detect(rows,full=True)
            if "autos" in exhaustive and not exhaustive["two_roots"]:
                assert set(exhaustive["autos"]) == truth
                count += 1
            elif "autos" in exhaustive:
                assert set(exhaustive["autos"]) == {p for p in truth if p[0] == 1}
                two_anchor_count += 1
    return dict(exhaustive_discrete=count, two_anchor_discrete=two_anchor_count,
                verified_invariant=invariant_fails)


def table_cases():
    projected = read(RECENT/"local.json")["cases"]
    refined = read(RECENT/"refine.json")["cases"]
    sources = read(SOURCES)
    for i,source in enumerate(sources):
        rows = from_ring(source["ring"],source["codes"])
        yield f"plant{i}_true",rows,source,None
        switched, switch_rule = switch(rows)
        yield f"plant{i}_switched",switched,None,switch_rule
    for record in projected[-2:]:
        yield record["name"]+"_original",list(map(frozenset,record["support"])),None,None
    for record in refined:
        name = record["name"].removesuffix("_true")+"_refit"
        yield name,list(map(frozenset,record["table"])),None,None


def main():
    checked = small()
    ties = read(TIES)["retained"]
    results = []
    for name,rows,plant,change in table_cases():
        start = time.monotonic()
        result = detect(rows)
        if plant:
            assert result["verdict"] == "CYCLIC"
            offsets, maps = derive(rows,result["cycles"][0])
            known_maps = {tuple(plant["ring"][(plant["ring"].index(a)+u)%len(rows)]
                                for a in range(len(rows))) for u in plant["codes"]}
            assert set(maps) == known_maps
            result["replay"] = verify_book(rows,maps,plant["rows"],ties)
            result["replay"].update(ring=result["cycles"][0], offsets=offsets,
                                    ring_sha256=sha(bytes(result["cycles"][0])),
                                    offsets_sha256=sha(bytes(offsets)))
        result.update(name=name, support=[sorted(row) for row in rows], switch=change,
                      support_sha256=sha(bytes(x for row in rows for x in sorted(row))),
                      wall=time.monotonic()-start)
        results.append(result)
        print(name,result["verdict"],len(result["histogram"]),len(result.get("autos",[])),
              round(result["wall"],3),flush=True)
    paths = [CORPUS,SOURCES,TIES,RECENT/"local.json",RECENT/"refine.json",HERE/"PLAN.md",Path(__file__)]
    receipt = dict(preflight=checked,cases=results,
                   hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in paths})
    with (HERE/"result.json").open("x",encoding="utf-8") as handle:
        json.dump(receipt,handle,separators=(",",":"))


if __name__ == "__main__":
    main()
