import hashlib
import itertools
import json
import runpy
from collections import Counter
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RANK = HERE.parent/"landing_skip_low_rank/run.py"
core = runpy.run_path(str(RANK))
driver = core["OLD"]
GEOM = HERE.parent/"landing_skip_translation_states/result.json"
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def constraints(a,b,pairs,skip,translated):
    labels = sorted(set(a)|set(b))
    ids = {x:i for i,x in enumerate(labels)}
    def row(terms):
        out = np.zeros(len(labels),dtype=np.int64)
        for x,c in terms:
            out[ids[x]] += c
        return out
    equations,used = [],[]
    for w,v in pairs:
        x,_,z = w
        h,_,k = v
        w_scale = 42 if w in skip else 1
        v_scale = 42 if v in skip else 1
        inp = row([(x,-w_scale),(z,w_scale)])
        if x!=z:
            used.append(inp)
        equations.append(inp+row([(h,v_scale),(k,-v_scale)]))
    for x,y,z in sorted(skip):
        equations.append(row([(x,1),(y,-2),(z,1)]))
    diffs = [row([(a0,1),(a1,-1),(b0,-1),(b1,1)])
             for (a0,a1),(b0,b1) in zip(itertools.pairwise(a),itertools.pairwise(b),strict=True)]
    if translated:
        equations.extend(diffs)
    form,_,pivots = core["reduce"](np.array(equations,dtype=np.int64)%P)
    free = sorted(set(range(len(labels)))-set(pivots))
    basis = np.eye(len(labels),dtype=np.int64)[:,free]
    basis[pivots] = -form[:len(pivots),free]%P
    if len(set(map(tuple,basis)))<len(labels):
        return "rank_collision",False
    if not translated and any(not np.any(diff@basis%P) for diff in diffs):
        return "translation_forced",False
    relative = [u@basis%P for u in used]
    for p,q in itertools.combinations(relative,2):
        if np.array_equal(2*p%P,q) or np.array_equal(2*q%P,p):
            return "doubling",False
    antipodal = len(relative)==2 and not np.any((relative[0]+relative[1])%P)
    return "survives",antipodal


def scan(rows,loc,windows,source):
    _,_,_,available,ids = driver["prepare"](rows,loc)
    q,book = ({s:i for i,s in enumerate(source["ring"])},set(source["codes"])) if source else ({},set())
    entries = []
    for w in windows:
        p,a,b = w["cells"][0]
        r,c,d = w["cells"][1]
        left,right = rows[p][a:b],rows[r][c:d]
        for i,j in itertools.combinations(range(len(left)),2):
            if not 3<=j-i<=7 or left[i]!=left[j] or right[i]!=right[j]:
                continue
            x,y = left[i:j+1],right[i:j+1]
            pairs = [(tuple(x[t-2:t+1]),tuple(y[t-2:t+1])) for t in range(2,len(x))]
            candidates = sorted({ids[v] for pair in pairs for v in pair if v in ids})
            true = []
            if source:
                for mode in candidates:
                    aa,bb,cc = map(q.__getitem__,available[mode])
                    if (bb-aa)%P==(cc-bb)%P and (bb-aa)%P in book:
                        true.append(mode)
            cases = []
            for t in (False,True):
                counts = Counter()
                accepted = []
                for flags in itertools.product((0,1),repeat=len(candidates)):
                    on = [k for k,val in zip(candidates,flags,strict=True) if val]
                    skip = {available[k] for k in on}
                    status,opposite = constraints(x,y,pairs,skip,t)
                    counts[status] += 1
                    if status=="survives":
                        accepted.append(dict(on=on,opposite=bool(opposite)))
                if source and not t:
                    assert true in [c["on"] for c in accepted]
                cases.append(dict(translated=t,counts=dict(counts),accepted=accepted))
            entries.append(dict(window=w["policy"],relative=[i,j],cells=[[p,a+i,a+j+1],[r,c+i,c+j+1]],
                flags=candidates,pairs=pairs,cases=cases))
    return dict(entries=entries,available=available)


def main():
    path = HERE/"result.json"
    assert not path.exists()
    corpus,src,ties = (driver[x] for x in ("CORPUS","SOURCES","POLICY"))
    locations = read(ties)["retained"]
    sources = read(src)
    rows = [s["rows"] for s in sources]+[read(corpus)["full"]]
    windows = [w["windows"] for w in read(GEOM)["cases"]]
    data = []
    for i,(r,w) in enumerate(zip(rows,windows,strict=True)):
        assert sum(map(len,r.values()))==1036
        outcome = scan(r,locations,w,sources[i] if i<2 else None)
        data.append(outcome)
        print(i,[(e["window"],e["relative"],len(e["flags"]),
                  [len(s["accepted"]) for s in e["cases"]]) for e in outcome["entries"]],flush=True)
    deps = [corpus,src,ties,RANK,GEOM,Path(__file__).resolve(),HERE/"PLAN.md"]
    out = dict(cases=data,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    path.write_text(json.dumps(out,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
