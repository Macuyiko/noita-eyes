"""Conditional label walks preserving literal shared runs and symbol histories."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def splits(rows):
    partners=defaultdict(set)
    for a,b in combinations(rows,2):
        streak=0
        for i in range(1,min(50,len(rows[a]),len(rows[b]))):
            if rows[a][i]==rows[b][i]:
                streak+=1
                continue
            if streak>=4:
                partners[a,i].add(b)
                partners[b,i].add(a)
            streak=0
    return partners


def score(rows,events):
    result=[]
    for (n,i),partners in sorted(events.items()):
        x=rows[n][i]
        own=x in rows[n][:i]
        other=[p for p in sorted(partners) if (x in rows[p][:i])!=own]
        direction=("own" if own else "other") if other else None
        result.append(dict(panel=n,position=i,value=x,direction=direction,matches=other))
    return dict(score=sum(r["direction"] is not None for r in result),
                own=sum(r["direction"]=="own" for r in result),
                other=sum(r["direction"]=="other" for r in result),events=result)


def fixed(rows):
    blocked={n:{a[0]} for n,a in rows.items()}
    for a,b in combinations(rows,2):
        for x,y in zip(rows[a],rows[b]):
            if x==y:
                blocked[a].add(x)
                blocked[b].add(y)
    return blocked


def chain(rows,blocked,seed):
    rng=Random(seed)
    out={n:a.copy() for n,a in rows.items()}
    groups={}
    options={}
    for n,a in rows.items():
        where=defaultdict(list)
        for i,x in enumerate(a):
            where[x].append(i)
        groups[n]=where
        movable=defaultdict(list)
        for x,positions in where.items():
            if x not in blocked[n]:
                movable[len(positions)].append(x)
        options[n]=[(x,y) for g in movable.values() for x,y in combinations(g,2)]
    names=[n for n in rows if options[n]]
    accept=0
    for _ in range(5000):
        n=rng.choice(names)
        x,y=rng.choice(options[n])
        a,b=groups[n][x],groups[n][y]
        if any(i<len(out[m]) and out[m][i]==y for i in a for m in rows if m!=n):
            continue
        if any(i<len(out[m]) and out[m][i]==x for i in b for m in rows if m!=n):
            continue
        for i in a:
            out[n][i]=y
        for i in b:
            out[n][i]=x
        groups[n][x],groups[n][y]=b,a
        accept+=1
    return out,accept


def fixture():
    rows={"a":[9,1,2,3,4,9],"b":[8,1,2,3,4,7],
          "c":[7,1,2,3,4,8]}
    r=score(rows,splits(rows))
    assert r["own"]==1 and r["other"]==2


def main():
    fixture()
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    blocked=fixed(rows)
    events=splits(rows)
    controls=[]
    for i in range(128):
        sample,accept=chain(rows,blocked,507000+i)
        controls.append(dict(seed=507000+i,accept=accept,rows=sample))
    controls_path=HERE/"controls.json"
    controls_path.write_text(json.dumps(controls,separators=(",",":"))+"\n")
    actual=score(rows,events)
    evaluated=[]
    for c in controls:
        sample=c["rows"]
        assert splits(sample)==events
        evaluated.append(dict(seed=c["seed"],**score(sample,events)))
    views={tuple((e["value"],e["direction"]) for e in r["events"]) for r in evaluated}
    results=dict(actual=actual,controls=evaluated,views=len(views),
                 score_histogram=dict(Counter(r["score"] for r in evaluated)))
    paths=(source,controls_path,HERE/"PLAN.md",Path(__file__))
    results["hashes"]={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(results,separators=(",",":"))+"\n")
    print(actual)
    print("score distribution",results["score_histogram"],"views",len(views),
          "accepted",min(c["accept"] for c in controls),max(c["accept"] for c in controls))


if __name__=="__main__":
    main()
