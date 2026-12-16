import itertools
import json
from collections import Counter, defaultdict

from matching import matching
from run import HERE, RECENT, ROOT, SOURCES, TIES, read, sha


def tuples_at(a, table):
    return (int(a in table[a]), len(table[a]), sum(a in row for row in table),
            sum(a in table[b] for b in table[a]),
            sum(a in table[c] for b in table[a] for c in table[b]))


def book(source, ring, shifts, table, ties):
    ordered = [tuple(ring[(ring.index(a)+shift)%83] for a in range(83)) for shift in shifts]
    known = [tuple(source["ring"][(source["ring"].index(a)+u)%83] for a in range(83))
             for u in source["codes"]]
    assert sorted(known) == sorted(ordered)
    assert all({p[a] for p in ordered} == table[a] for a in range(83))
    emitted = {}
    for a,b in itertools.permutations(range(83),2):
        hit = {}
        for i,p in enumerate(ordered):
            x = p[p[a]] if p[a]==b else p[a]
            assert x not in hit and x != b
            hit[x] = i
            initial = p.index(x)
            assert (p.index(b) if initial==b else initial) == a
        emitted[a,b] = hit
    controls = {(panel,i):emitted[row[i-2],row[i-1]][row[i]]
                for panel,row in source["rows"].items() for i in range(3,len(row))}
    assert len(controls)==1009
    assert all(controls[tuple(l)]==controls[tuple(r)] for l,r in (t["cells"] for t in ties))
    return sha(bytes(a for p in sorted(ordered) for a in p))


def audit_symmetry(result):
    sources = read(SOURCES)
    ties = read(TIES)["retained"]
    verified = {}
    for case in result["cases"]:
        name = case["name"]
        table = list(map(set,case["support"]))
        assert case["support_sha256"] == sha(bytes(x for row in table for x in sorted(row)))
        features = [tuples_at(a,table) for a in range(len(table))]
        assert [[list(signature),count] for signature,count in sorted(Counter(features).items())] == case["histogram"]
        if case["switch"]:
            a,b,x,y = case["switch"]
            original = verified[name.replace("_switched","_true")]
            rebuilt = [row.copy() for row in original]
            rebuilt[a].remove(x)
            rebuilt[b].remove(y)
            assert y not in rebuilt[a] and x not in rebuilt[b]
            rebuilt[a].add(y)
            rebuilt[b].add(x)
            assert rebuilt == table and len({a,b,x,y})==4
        if case["verdict"] == "NONTRANSITIVE_INVARIANT":
            a,b = case["distinct_at"]
            assert features[a] != features[b]
            continue
        assert name.endswith("_true") and case["verdict"]=="CYCLIC"
        verified[name] = table
        for p in case["autos"]:
            assert sorted(p) == list(range(83))
            assert all(all((b in table[a]) == (p[b] in table[p[a]]) for b in range(83)) for a in range(83))
        recovered = case["replay"]
        ring,shifts = recovered["ring"],recovered["offsets"]
        assert sorted(ring) == list(range(83))
        assert ring[0] == 0 and sha(bytes(ring)) == recovered["ring_sha256"]
        assert sha(bytes(shifts)) == recovered["offsets_sha256"]
        source = sources[int(name[5])]
        assert book(source,ring,shifts,table,ties) == recovered["book_sha256"]
    assert len(verified)==2
    return len(verified)


def partition(table, classes):
    parent = {(a,b):(a,b) for a,row in enumerate(table) for b in row}

    def root(edge):
        while edge != parent[edge]:
            edge = parent[edge]
        return edge

    for group in classes:
        same = set()
        for a,b,c in group:
            same.update([(a,c)] if c in table[a] else [(a,b),(b,c)])
        starter,*others = sorted(same)
        for edge in others:
            parent[root(edge)] = root(starter)
    return {edge:root(edge) for edge in parent}


def audit_matching(result, sym):
    mode = read(RECENT.parent/"landing_skip_permutation_modes/result.json")["cases"]
    tables = {r["name"]:r["support"] for r in sym["cases"]}
    checked = 0
    for case in result["cases"]:
        name = case["name"]
        i = int(name[5]) if name.startswith("plant") else 2
        cls = mode[i]["cases"][1]["classes"]
        table = tables[name]
        mapping = partition(table,cls)
        parts = defaultdict(list)
        for edge,rep in mapping.items():
            parts[rep].append(edge)
        assert len(parts)==case["components"]
        failures = {}
        hashed = bytearray()
        for groups in parts.values():
            fixed = dict(groups)
            targets = set(fixed.values())
            adjacency = {x:[] for x in range(83) if x not in fixed}
            for x,edges in adjacency.items():
                for y in table[x]:
                    if y in targets:
                        continue
                    bad = any((b==x and a!=b and y in table[a])
                              or (y==a and x!=y and b in table[x]) for a,b in groups)
                    if not bad:
                        edges.append(y)
            found,hall = matching(adjacency)
            if hall:
                failures[tuple(groups)] = hall
            else:
                recovered = fixed | found
                assert len(set(recovered.values()))==83
                assert all(recovered[x] in table[x] for x in recovered)
                hashed.extend(recovered[a] for a in range(83))
            checked += 1
        assert failures == {tuple(map(tuple,r["edges"])):{k:r[k] for k in ("left","right")}
                            for r in case["failed"]}
        assert sha(hashed)==case["successful_matchings_sha256"]
        print(name,len(parts),len(failures),flush=True)
    return checked


def main():
    inputs = HERE/"result.json", HERE/"matching.json"
    first,second = map(read,inputs)
    for artifact in (first,second):
        assert all(sha((ROOT/path).read_bytes())==digest for path,digest in artifact["hashes"].items())
    receipt = dict(status="PASS", recovered_controls=audit_symmetry(first),
                   verified_component_matchings=audit_matching(second,first),
                   hashes={p.name:sha(p.read_bytes()) for p in (*inputs,HERE/"check.py")})
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
