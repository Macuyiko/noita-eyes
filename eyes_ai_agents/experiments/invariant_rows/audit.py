"""Independently verify partitions, complete their maps, and replay certificates."""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import hashlib
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = spec_from_file_location("capacity_audit",ROOT/"experiments/product_action/audit.py")
capacity = module_from_spec(spec)
spec.loader.exec_module(capacity)


def completion(maps, width, block):
    assert len(block) == 84
    rows = [sorted(a for a,b in enumerate(block) if b==r) for r in range(84//width)]
    assert all(len(row)==width for row in rows)
    actions = []
    for edges in maps:
        partial = dict(edges)
        assert len(partial) == len(set(partial.values())) == len(edges)
        row_map = {}
        for a,b in edges:
            assert row_map.setdefault(block[a],block[b]) == block[b]
        free_in = sorted(set(range(len(rows)))-row_map.keys())
        free_out = sorted(set(range(len(rows)))-set(row_map.values()))
        row_map.update(zip(free_in,free_out,strict=True))
        complete = dict(partial)
        for r,s in row_map.items():
            missing = [a for a in rows[r] if a not in partial]
            targets = sorted(set(rows[s])-set(partial.values()))
            complete.update(zip(missing,targets,strict=True))
        assert set(complete) == set(complete.values()) == set(range(84))
        assert all(complete[a]==b for a,b in edges)
        actions.append([complete[a] for a in range(84)])
    return actions


def main():
    output = {}
    for file in ("result.json",):
        result = json.loads((HERE/file).read_bytes())
        assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
                   for p,h in result["hashes"].items())
        output[file] = {}
        layout = list(range(84))
        Random(49484).shuffle(layout)
        true_block = [layout.index(a)//4 for a in range(84)]
        completion(result["cases"]["positive"]["maps"],4,true_block)
        for name,case in result["cases"].items():
            maps = case["maps"]
            verified = {}
            for key,row in case["sizes"].items():
                width = int(key)
                state = row["status"]
                if "block" in row:
                    verified[key] = completion(maps,width,row["block"])
                elif state=="DEGREE_EXCLUDED":
                    a = row["label"]
                    possible = [b for b in range(84) if b!=a and
                                capacity.forced_class(maps,a,b)<=width]
                    assert possible==row["compatible"] and len(possible)<width-1
                elif state=="CLIQUE_EXCLUDED":
                    clique = row["clique"]
                    assert len(clique)>84//width
                    assert all(capacity.forced_class(maps,a,b)>width
                               for a,b in combinations(clique,2))
            output[file][name] = verified
            print(file,name,Counter(r["status"] for r in case["sizes"].values()),
                  "widths with replay",list(verified))
    paths = [HERE/"result.json",Path(__file__),
             ROOT/"experiments/product_action/audit.py"]
    payload = dict(full_actions=output,hashes={
        str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"completion_audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
