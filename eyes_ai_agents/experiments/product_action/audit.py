"""Pure-Python row-capacity certificates, independent of CP-SAT."""
from itertools import combinations
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CLIQUE = {"joint11": [77,67,73,13,23,49,6,19],
          "joint12": [73,21,54,6,10,77,31,63],
          "registered": [22,51,62,73,8]}


DROP_CLIQUES = {
    (11,1): [77,13,73,44,72,21,34,62],
    (11,2): [22,54,47,42,16,18,77,60],
    (12,1): [77,63,21,73,79,67,13,6],
    (12,2): [54,21,47,16,42,5,61,65],
}


def forced_class(maps, a, b):
    groups = [{a,b}]
    operations = [dict(e) for edges in maps
                  for e in (edges, [(v,u) for u,v in edges])]
    changed = True
    while changed:
        changed = False
        for op in operations:
            for group in groups[:]:
                incoming = {op[x] for x in group if x in op}
                if len(incoming) < 2 or any(incoming <= g for g in groups):
                    continue
                touched = [g for g in groups if g & incoming]
                groups = [g for g in groups if not g & incoming]
                groups.append(incoming.union(*touched))
                changed = True
    return max(map(len,groups))


def literal_replay(result, maps, height, width):
    cells = result["cells"]
    assert len(cells) == len(set(cells)) == 83
    assert all(0 <= x < height*width for x in cells)
    for (rp,cp), edges in zip(result["generators"],maps,strict=True):
        assert set(rp) == set(range(height)) and len(rp) == height
        assert set(cp) == set(range(width)) and len(cp) == width
        action = [r*width+c for r in rp for c in cp]
        assert all(action[cells[a]] == cells[b] for a,b in edges)


def main():
    run = json.loads((HERE/"result.json").read_bytes())
    source = ROOT/"experiments/projective_eye_maps/result.json"
    old = json.loads(source.read_bytes())["results"]
    registered = old["registered"]["maps"]
    cases = {"registered": registered, "positive": run["positive"]}
    cases.update({f"joint{g}":registered+old[f"caboose{g}"]["maps"] for g in (11,12)})
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest() == h
               for p,h in run["hashes"].items())
    cert = {}
    for name, clique in CLIQUE.items():
        maps = cases[name]
        pairs = [(a,b,forced_class(maps,a,b)) for a,b in combinations(clique,2)]
        if name.startswith("joint"):
            assert min(k for a,b,k in pairs) > 42
        else:
            for n,w in ((3,42),(4,28),(5,21)):
                assert all(k>w for a,b,k in pairs if a in clique[:n] and b in clique[:n])
        single_drop = [sum(forced_class(maps[:i]+maps[i+1:],a,b)>42
                           for a,b in combinations(clique,2)) for i in range(len(maps))]
        cert[name] = dict(clique=clique,pairs=pairs,
                          above_42_after_single_map_drop=single_drop)
        print(name, min(k for a,b,k in pairs), single_drop)
    for (gap, drop), clique in DROP_CLIQUES.items():
        original = cases[f"joint{gap}"]
        assert set(map(tuple,original[4])) <= set(map(tuple,original[0]))
        maps = [edges for i,edges in enumerate(original) if i not in (drop,4)]
        pairs = [(a,b,forced_class(maps,a,b)) for a,b in combinations(clique,2)]
        minimum = min(k for a,b,k in pairs)
        assert minimum > 42
        cert[f"joint{gap}_drop{drop}"] = dict(clique=clique,pairs=pairs)
        print(f"joint{gap}_drop{drop}", minimum)
    for name, maps in cases.items():
        for dims, result in run["results"][name].items():
            if result["status"] in ("OPTIMAL","FEASIBLE"):
                literal_replay(result,maps,*map(int,dims.split("x")))
    paths = (source,HERE/"result.json",Path(__file__))
    cert["hashes"] = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in paths}
    (HERE/"certificate.json").write_text(json.dumps(cert,indent=2)+"\n")


if __name__ == "__main__":
    main()
