import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
check = runpy.run_path(str(HERE/"check.py"))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze(source,ties):
    ring,book,_ = check["anchored"](source)
    _,skips = check["decode"](source["rows"],ties,ring,book)
    active = {17,36}
    equations = []
    mids = set()
    for t in ties:
        w,v = [tuple(source["rows"][p][j-2:j+1]) for p,j in t["cells"]]
        active.update(w+v)
        arr = [0]*84
        for k,(a,b,c) in enumerate((w,v)):
            scale = (42 if skips[(a,b,c)] else 1)*(1 if k==0 else -1)
            arr[a] -= scale
            arr[c] += scale
            if skips[(a,b,c)]:
                mids.add((a,b,c))
        equations.append(arr)
    for a,b,c in sorted(mids):
        row = [0]*84
        row[a],row[b],row[c] = 1,-2,1
        equations.append(row)
    for label,position in [(17,0),(36,1)]:
        row = [0]*84
        row[label],row[-1] = 1,position
        equations.append(row)
    rank = [ring.index(x) for x in range(83)]
    basis = {}
    for row in equations:
        for index,other in basis.items():
            q = row[index]%83
            row = [(x-q*y)%83 for x,y in zip(row,other,strict=True)]
        pivot = next((i for i in range(83) if row[i]%83),None)
        if pivot is None:
            assert row[-1]%83==0
            continue
        inv = pow(row[pivot]%83,-1,83)
        basis[pivot] = [x*inv%83 for x in row]
    for i in reversed(basis):
        for j in basis:
            if i!=j and basis[j][i]:
                q = basis[j][i]
                basis[j] = [(x-q*y)%83 for x,y in zip(basis[j],basis[i],strict=True)]
    assigned = {}
    for label,values in basis.items():
        if sum(a!=0 for a in values[:-1])==1:
            assert rank[label]==values[-1]
            assigned[label] = values[-1]
    assert all(sum(a*b for a,b in zip(row[:-1],rank,strict=True))%83==row[-1] for row in equations)
    return dict(active=len(active),rank=len(basis),free_active=len(active)-len(basis),fixed=assigned,
                inactive=sorted(set(range(83))-active))


def main():
    source = HERE.parent/"suffix_ring_landing_skip/sources.json"
    policy = HERE.parent/"suffix_ring_all_inside/result.json"
    ties = read(policy)["retained"]
    report = [analyze(s,ties) for s in read(source)]
    deps = [source,policy,HERE/"check.py",HERE/"MODES_PLAN.md",Path(__file__).resolve()]
    out = dict(cases=report,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    (HERE/"modes.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print([(r["active"],r["rank"],r["free_active"],len(r["fixed"])) for r in report])


if __name__=="__main__":
    main()
