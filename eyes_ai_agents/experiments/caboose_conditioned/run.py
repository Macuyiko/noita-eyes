"""Conditional Euler bridge controls and four/six-copy repetition forecasts."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ANCHORS = (("E1",40),("E1",68),("W1",40),("W1",70),("E2",45),("E2",80))
FOUR = ANCHORS[2:]


def motifs(rows):
    counts = Counter(tuple(x[i:i+4]) for x in rows.values() for i in range(len(x)-3))
    return {k:v for k,v in counts.items() if v>1}


def fixed_cells(rows, repeated):
    fixed = {n:set(range(4)) | {len(row)-1} for n,row in rows.items()}
    for n,a in ANCHORS:
        fixed[n].update(range(a,a+9))
    for n,row in rows.items():
        for i in range(len(row)-3):
            if tuple(row[i:i+4]) in repeated:
                fixed[n].update(range(i,i+4))
    return {n:sorted(indices) for n,indices in fixed.items()}


def shuffle_bridge(path, rng):
    adjacent = defaultdict(list)
    for a,b in zip(path,path[1:]):
        adjacent[a].append(b)
    for targets in adjacent.values():
        rng.shuffle(targets)
    stack, out = [path[0]], []
    while stack:
        a = stack[-1]
        if adjacent[a]:
            stack.append(adjacent[a].pop())
        else:
            out.append(stack.pop())
    out.reverse()
    assert len(out)==len(path) and out[-1]==path[-1]
    return out


def control(rows, fixed, rng):
    out = {}
    for n,row in rows.items():
        x = row.copy()
        for a,b in zip(fixed[n],fixed[n][1:]):
            if b>a+1:
                x[a:b+1] = shuffle_bridge(row[a:b+1],rng)
        out[n] = x
    return out


def evaluation_cells(rows):
    return tuple(tuple(rows[n][start+9:start+27]) for n,start in ANCHORS)


def examine(rows, copies):
    names = sorted({n for n,_ in copies})
    candidates = [(None,0,0),*product(names,range(9,21),range(1,4))]
    scored = []
    for panel,gap,skip in candidates:
        first = [{} for _ in copies]
        repeat = []
        length = 0
        for k in range(24):
            columns = [rows[n][s+k+(skip if n==panel and k>=gap else 0)]
                       for n,s in copies]
            old = [d.setdefault(x,k) for d,x in zip(first,columns,strict=True)]
            if len(set(old))>1:
                break
            length += 1
            if k>=9 and old[0]!=k:
                repeat.append([old[0],k])
        assert length>=9
        scored.append(dict(gap=[panel,gap,skip],length=length,repeat=repeat))
    best = max((len(r["repeat"]),r["length"]) for r in scored)
    return dict(score=best,winners=[r for r in scored if
                                   (len(r["repeat"]),r["length"])==best],
                n=len(candidates),no_gap=scored[0])


def plant():
    pattern = [0,1,2,3,4,1,5,2,4,6,1,7,4,0,6,2,7,3,8,0,9,4,3,7]
    rows = {"E2":[], "W1":[]}
    copies = []
    for i,n in enumerate(("E2","W1","E2","W1")):
        copies.append((n,len(rows[n])))
        labels = [(13*x+7*i)%83 for x in pattern]
        if n=="W1":
            labels[11:11] = [81,82]
        rows[n].extend(labels+[80,79,78])
    result = examine(rows,copies)
    assert result["winners"] == [
        dict(gap=["W1",11,2],length=24,
             repeat=[[pattern.index(x),i] for i,x in enumerate(pattern)
                     if i>=9 and pattern.index(x)<i])]
    return result


def main():
    src=ROOT/"data/corpus.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    repeated=motifs(rows)
    fixed=fixed_cells(rows,repeated)
    seen={evaluation_cells(rows)}
    controls=[]
    for j in range(128):
        seed=497000+j
        rng=Random(seed)
        for attempt in range(1,33):
            out=control(rows,fixed,rng)
            view=evaluation_cells(out)
            if view not in seen and motifs(out)==repeated:
                seen.add(view)
                controls.append(dict(seed=seed,attempt=attempt,full=out))
                break
    # Freeze admitted corpora before scoring.
    path=HERE/"controls.json"
    path.write_text(json.dumps(controls,separators=(",",":"))+"\n")
    evaluate=lambda c:dict(four=examine(c,FOUR),six=examine(c,ANCHORS))
    data=dict(actual=evaluate(rows),plant=plant(),
              controls=[dict(seed=c["seed"],results=evaluate(c["full"])) for c in controls])
    paths=(src,HERE/"PLAN.md",Path(__file__),path)
    data["hashes"]={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(data,indent=2)+"\n")
    print("admitted",len(controls))
    for key in ("four","six"):
        x=data["actual"][key]
        frequencies=Counter(tuple(c["results"][key]["score"]) for c in data["controls"])
        print(key,x,"controls",sorted(frequencies.items()))


if __name__=="__main__":
    main()
