import ctypes as c
import hashlib
import itertools
import json
import random
import runpy
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROOTS = HERE.parent
P = 83
CORPUS = ROOT / "data/corpus.json"
POLICY = ROOTS / "suffix_ring_all_inside/result.json"
REFIT = ROOTS / "landing_skip_permutation_coloring/refine.json"
SWAP = ROOTS / "landing_skip_solvable_updates/swap.json"
PREPARE = ROOTS / "landing_skip_permutation_coloring/prepare.py"
MODE = ROOTS / "landing_skip_permutation_modes/run.py"
DLL = HERE/"search.dll"
read = lambda path: json.loads(path.read_bytes())
helpers = runpy.run_path(str(PREPARE))
sha = helpers["sha"]


def synthetic(full, ties, k):
    rng = random.Random(966000+k)
    rank = list(range(P))
    rng.shuffle(rank)
    inverse = {a:i for i,a in enumerate(rank)}
    chart = read(SWAP)["cases"][5]
    assert chart["shift"]==5 and chart["capacity"]==41
    offsets = chart["ordinary"][:k-1]
    maps = [[rank[(inverse[a]+u)%P] for a in range(P)] for u in offsets]
    special = [rank[(inverse[a]+5)%P] for a in range(P)]
    a,b = rank[:2]
    special[a],special[b] = special[b],special[a]
    maps.append(special)
    cells = [(panel,j) for panel,row in full.items() for j in range(3,len(row))]
    parent = {cell:cell for cell in cells}

    def root(cell):
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    for tie in ties:
        a,b = map(tuple,tie["cells"])
        parent[root(b)] = root(a)
    draw = {c:rng.randrange(k) for c in sorted({root(c) for c in cells})}
    sequence = [draw[root(cell)] for cell in cells]
    rows = {panel:row[:3] for panel,row in full.items()}
    for (panel,j),u in zip(cells,sequence,strict=True):
        a,b = rows[panel][-2:]
        f = maps[u]
        rows[panel].append(f[b] if f[a]==b else f[a])
    assert physical(maps,rows,ties)["inputs"] == sequence
    assert len(set(sequence)) == k
    return dict(rows=rows,maps=maps,inputs=sequence,rank=rank,ordinary=offsets)


def physical(maps, rows, ties):
    assert all(sorted(p) == list(range(P)) for p in maps)
    lookup = {}
    for a,b in itertools.permutations(range(P),2):
        for i,p in enumerate(maps):
            q = p[b] if p[a]==b else p[a]
            assert q!=b and (a,b,q) not in lookup
            lookup[a,b,q] = i
    decoded = {(panel,j):lookup[tuple(row[j-2:j+1])] for panel,row in rows.items()
               for j in range(3,len(row))}
    assert len(decoded) == 1009
    assert all(decoded[tuple(l)] == decoded[tuple(r)] for l,r in (t["cells"] for t in ties))
    return dict(inputs=list(decoded.values()),states=len(lookup))


def graph(rows, ties, support):
    literals = {(panel,j):tuple(row[j-2:j+1])
                for panel,row in rows.items() for j in range(3,len(row))}
    classes = runpy.run_path(str(MODE))["groups"](literals,ties)
    report, groups, ids, edges = helpers["inspect"](classes,support,True)
    assert not report["conflicts"] and not report["hall"]
    pins = [-1]*len(groups)
    for code,b in enumerate(sorted(support[0])):
        pins[ids[0,b]] = code
    adjacency = [[] for _ in pins]
    for a,b in sorted(edges):
        adjacency[a].append(b)
        adjacency[b].append(a)
    offsets = [0]
    flattened = []
    for row in adjacency:
        flattened.extend(row)
        offsets.append(len(flattened))
    return dict(pins=pins,edges=sorted(edges),offsets=offsets,flattened=flattened,
                edge_id=[(a,b,v) for (a,b),v in ids.items()])


def compile_code():
    build = read(ROOTS/"naugam_origin_dfs/build.json")
    cmd = [build["compiler"],"cc","-O3","-shared","-o",str(DLL),str(HERE/"search.c")]
    subprocess.run(cmd,check=True,timeout=60)
    return cmd


def search_function():
    function = c.CDLL(str(DLL)).color_search
    ip = c.POINTER(c.c_int)
    function.argtypes = [c.c_int,c.c_int,ip,ip,ip,c.c_uint64,c.c_int,c.c_int,ip,ip]
    function.restype = c.c_int
    return function


def search(graph, k, seeds, moves, seconds):
    fn = search_function()

    def alloc(seq):
        return (c.c_int*len(seq))(*seq)

    pins,offsets,edges = (alloc(graph[x]) for x in ("pins","offsets","flattened"))

    def trial(seed):
        result, record = (c.c_int*len(pins))(), (c.c_int*4)()
        start = time.monotonic()
        value = fn(len(pins),k,offsets,edges,pins,seed,moves,seconds,result,record)
        observed = list(result)
        assert all(0 <= a < k for a in observed)
        assert all(b<0 or b==a for a,b in zip(observed,pins,strict=True))
        assert value == sum(observed[a]==observed[b] for a,b in graph["edges"])
        return dict(seed=seed,score=value,record=list(record),wall=time.monotonic()-start,
                    colors=observed)

    with ThreadPoolExecutor(max_workers=len(seeds)) as executor:
        return list(executor.map(trial,seeds))


def preflight():
    triangle = dict(pins=[0,-1,-1],offsets=[0,2,4,6],flattened=[1,2,0,2,0,1],
                    edges=[(0,1),(0,2),(1,2)])
    for k in (2,3):
        expected = min(sum(x[a]==x[b] for a,b in triangle["edges"])
                       for x in itertools.product(range(k),repeat=3) if x[0]==0)
        assert expected == search(triangle,k,[966000+k],64,3)[0]["score"]


def instance(graph_data,k,known=None):
    profile = json.dumps(graph_data,separators=(",",":")).encode("ascii")
    if known:
        permutation = sorted(known,key=lambda p:p[0])
        colors = [-1]*len(graph_data["pins"])
        for a,b,v in graph_data["edge_id"]:
            code, = (i for i,p in enumerate(permutation) if p[a]==b)
            assert colors[v] in (-1,code)
            colors[v] = code
        assert all(colors[a]!=colors[b] for a,b in graph_data["edges"])
        assert all(c<0 or c==colors[i] for i,c in enumerate(graph_data["pins"]))
    else:
        colors = None
    runs = search(graph_data,k,[966100+k*100+i for i in range(16)],150000,60)
    best = min(runs,key=lambda x:(x["score"],x["seed"]))
    meta = dict(k=k, vertices=len(graph_data["pins"]), edges=len(graph_data["edges"]),
                graph_sha256=hashlib.sha256(profile).hexdigest(),
                known_colors=colors,runs=runs,best_seed=best["seed"],best_score=best["score"])
    if best["score"] == 0:
        maps = [[None]*P for _ in range(k)]
        for a,b,i in graph_data["edge_id"]:
            maps[best["colors"][i]][a]=b
        meta["recovered_maps"] = maps
    return meta


def main():
    command = compile_code()
    preflight()
    full = read(CORPUS)["full"]
    ties = read(POLICY)["retained"]
    refits = {case["k"]:case["table"] for case in read(REFIT)["cases"] if case["name"].startswith("eyes")}
    paths = [CORPUS,POLICY,REFIT,SWAP,PREPARE,MODE,DLL,HERE/"search.c",HERE/"PLAN.md",Path(__file__)]
    receipt = dict(cases=[],compile_command=command,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths})
    for k in (17,37):
        control = synthetic(full,ties,k)
        support = [{m[a] for m in control["maps"]} for a in range(P)]
        specs = [("control",control["rows"],support,control["maps"],control),
                 ("eyes",full,list(map(set,refits[k])),None,None)]
        for label,rows,support,known,record in specs:
            if label=="eyes" and receipt["cases"][-1]["best_score"]:
                print("eyes",k,"UNRUN_CONTROL_GATE",flush=True)
                break
            print(label,k,"graph",flush=True)
            spec = instance(graph(rows,ties,support),k,known)
            if "recovered_maps" in spec:
                spec["replay"] = physical(spec["recovered_maps"],rows,ties)
            spec.update(label=label,control=record)
            receipt["cases"].append(spec)
            print(label,k,spec["best_score"],[r["score"] for r in spec["runs"]],flush=True)
            (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
