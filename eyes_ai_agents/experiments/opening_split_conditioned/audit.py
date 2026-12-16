"""Independent repeat-mask audit and header-sensitivity breakdown."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def events(rows):
    out=defaultdict(list)
    for a,b in combinations(rows,2):
        x,y=rows[a],rows[b]
        for i in range(5,min(50,len(x),len(y))):
            if x[i]!=y[i] and x[i-4:i]==y[i-4:i]:
                out[a,i].append(b)
                out[b,i].append(a)
    return out


def independent(rows,eligible,start=0):
    result=[]
    for n,i in sorted(eligible):
        x=rows[n][i]
        loc=[j for j in range(start,i) if rows[n][j]==x]
        matching=[]
        history={}
        for p in sorted(eligible[n,i]):
            where=[j for j in range(start,i) if rows[p][j]==x]
            if bool(loc)!=bool(where):
                matching.append(p)
                history[p]=where
        direction=("own" if loc else "other") if matching else None
        result.append((dict(panel=n,position=i,value=x,direction=direction,matches=matching),
                       {"own":loc,"others":history}))
    return result


def signature(a):
    first={}
    return [first.setdefault(x,i) for i,x in enumerate(a)]


def main():
    source=ROOT/"data/corpus.json"
    actual=json.loads(source.read_bytes())["full"]
    assert sum(map(len,actual.values()))==1036
    result=json.loads((HERE/"result.json").read_bytes())
    controls=json.loads((HERE/"controls.json").read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
    eligible=events(actual)
    hist=Counter()
    omitted=Counter()
    tails=Counter()
    view=set()
    align={ (a,b):tuple(x==y for x,y in zip(actual[a],actual[b]))
            for a,b in combinations(actual,2)}
    pool=Counter(x for a in actual.values() for x in a)
    signatures={n:signature(a) for n,a in actual.items()}
    for control,scored in zip(controls,result["controls"],strict=True):
        sample=control["rows"]
        assert control["seed"]==scored["seed"] and control["accept"]<=5000
        assert Counter(x for a in sample.values() for x in a)==pool
        assert all(signature(a)==signatures[n] and Counter(a)==Counter(actual[n])
                   and a[0]==actual[n][0] for n,a in sample.items())
        for (a,b),flags in align.items():
            assert tuple(x==y for x,y in zip(sample[a],sample[b]))==flags
            assert all(not eq or sample[a][i]==actual[a][i] for i,eq in enumerate(flags))
        assert events(sample)==eligible
        r=independent(sample,eligible)
        assert [e for e,h in r]==scored["events"]
        full=sum(e["direction"] is not None for e,h in r)
        hist[full]+=1
        omitted[sum(e["direction"] is not None for e,h in independent(sample,eligible,1))]+=1
        tails[sum(e["direction"]=="other" for e,h in r)]+=1
        view.add(tuple((e["value"],e["direction"]) for e,h in r))
    actual_scored=independent(actual,eligible)
    assert [e for e,h in actual_scored]==result["actual"]["events"]
    assert dict(hist)=={int(k):v for k,v in result["score_histogram"].items()}
    assert len(view)==result["views"]
    hit=[e|{"history":h} for e,h in actual_scored if e["direction"]]
    headers_out=sum(e["direction"] is not None for e,h in independent(actual,eligible,1))
    audit=dict(actual_hits=hit,headers_out=headers_out,control_histogram=dict(hist),
               omitted_header_histogram=dict(omitted),other_only_histogram=dict(tails))
    print(audit)
    paths=(source,HERE/"result.json",HERE/"controls.json",Path(__file__))
    audit["hashes"]={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n")


if __name__=="__main__":
    main()
