import json
import runpy
import time

from run import HERE, RECENT, ROOT, SOURCES, from_ring, read, sha


partition = runpy.run_path(str(RECENT/"prepare.py"))["components"]


def residual(rows, edges):
    pinned = dict(edges)
    inverse = {b:a for a,b in edges}
    assert len(pinned)==len(inverse)==len(edges)
    return {a:[b for b in sorted(row) if b not in inverse
               and (a not in inverse or inverse[a] == a or b not in rows[inverse[a]])
               and (b not in pinned or pinned[b] not in row)]
            for a,row in enumerate(rows) if a not in pinned}


def matching(graph):
    right = {}

    def augment(a, visited):
        for b in graph[a]:
            if b in visited:
                continue
            visited.add(b)
            if b not in right or augment(right[b],visited):
                right[b] = a
                return True
        return False

    for a in sorted(graph,key=lambda r: (len(graph[r]),r)):
        visited = set()
        if not augment(a,visited):
            left = sorted({a,*(right[b] for b in visited)})
            assert {b for a in left for b in graph[a]} == visited
            assert len(left) > len(visited)
            return None,dict(left=left,right=sorted(visited))
    result = {a:b for b,a in right.items()}
    assert len(result)==len(graph) and all(result[a] in bx for a,bx in graph.items())
    return result,None


def inspect(table, classes, source):
    start = time.monotonic()
    groups,_ = partition(classes,table)
    known = None
    if source:
        ring = source["ring"]
        known = [[ring[(ring.index(a)+code)%len(ring)] for a in range(len(ring))]
                 for code in source["codes"]]
    failures = []
    minimum = len(table)
    match_hash = bytearray()
    for group in groups:
        edges = sorted(group)
        graph = residual(table,edges)
        degree = min(map(len,graph.values()),default=len(table))
        minimum = min(minimum,degree)
        if known:
            perm, = (p for p in known if all(p[a] == b for a,b in edges))
            assert all(perm[a] in row for a,row in graph.items())
        result,proof = matching(graph)
        if proof:
            failures.append(dict(edges=edges,**proof))
        else:
            by_row = result | dict(edges)
            match_hash.extend(by_row[a] for a in range(len(table)))
    return dict(components=len(groups), failed=failures, minimum_remaining_degree=minimum,
                successful_matchings_sha256=sha(match_hash), wall=time.monotonic()-start)


def main():
    sources = read(SOURCES)
    supported = read(RECENT/"refine.json")["cases"]
    mode_input = RECENT.parent/"landing_skip_permutation_modes/result.json"
    baseline = read(mode_input)["cases"]
    cases = []
    for i,record in enumerate(supported):
        cls = baseline[min(i,2)]["cases"][1]["classes"]
        name = record["name"]
        if i < 2:
            cases.append((name,from_ring(sources[i]["ring"],sources[i]["codes"]),cls,sources[i]))
        cases.append((name.removesuffix("_true")+"_refit",list(map(frozenset,record["table"])),cls,None))
    outcomes = []
    for name,table,classes,source in cases:
        result = inspect(table,classes,source)
        if source:
            assert not result["failed"]
        print(name,result["components"],len(result["failed"]),
              result["minimum_remaining_degree"],round(result["wall"],3),flush=True)
        outcomes.append(dict(name=name,**result))
    paths = (SOURCES,RECENT/"refine.json",mode_input,RECENT/"prepare.py",
             HERE/"MATCHING_PLAN.md",HERE/"matching.py")
    with (HERE/"matching.json").open("x",encoding="utf-8") as out:
        json.dump(dict(cases=outcomes, hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes())
                                               for p in paths}),out,separators=(",",":"))


if __name__ == "__main__":
    main()
