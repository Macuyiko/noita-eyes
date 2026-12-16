import hashlib
import json
import runpy
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
search = runpy.run_path(str(HERE.parent/"landing_skip_sparse_modes/run.py"))


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def matrix_for(rows,windows,mask):
    edges = []
    matrix = []
    for w in windows:
        if not mask >> w["policy"] & 1:
            continue
        x,a,b = w["cells"][0]
        y,c,d = w["cells"][1]
        origin = (rows[x][a],rows[y][c])
        for offset,(u,v) in enumerate(zip(rows[x][a:b],rows[y][c:d],strict=True)):
            f = [0]*83
            for label,value in [(u,-1),(v,1),(origin[0],1),(origin[1],-1)]:
                f[label] += value
            matrix.append(f)
            edges.append((w["policy"],offset))
    return np.array(matrix,dtype=np.int64)%83,edges


def scan(rows,windows):
    results = []
    for mask in range(1,8):
        matrix,edges = matrix_for(rows,windows,mask)
        collisions,expr = search["elimination"](matrix)
        proof = None
        if collisions:
            a,b = min(collisions,key=lambda pair:int(np.count_nonzero((expr[pair[0]]-expr[pair[1]])%83)))
            row = (expr[a]-expr[b])%83
            target = [0]*83
            target[a],target[b] = 1,82
            assert (row@matrix%83).tolist()==target
            proof = dict(labels=[a,b],edges=[[*edges[i],int(weight)] for i,weight in enumerate(row) if weight])
        results.append(dict(mask=mask,collisions=len(collisions),proof=proof))
    return results


def main():
    corpus = ROOT/"data/corpus.json"
    src = HERE.parent/"suffix_ring_landing_skip/sources.json"
    prior = HERE/"result.json"
    out = HERE/"joint.json"
    assert not out.exists()
    plants = read(src)
    rows = [s["rows"] for s in plants]+[read(corpus)["full"]]
    cases = [scan(r,p["windows"]) for r,p in zip(rows,read(prior)["cases"],strict=True)]
    for i,result in enumerate(cases):
        print(i,[(c["mask"],c["collisions"],c["proof"]) for c in result],flush=True)
    deps = [corpus,src,prior,Path(__file__).resolve(),HERE/"JOINT_PLAN.md",
            HERE.parent/"landing_skip_sparse_modes/run.py"]
    out.write_text(json.dumps(dict(cases=cases,hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in deps}),
        separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
