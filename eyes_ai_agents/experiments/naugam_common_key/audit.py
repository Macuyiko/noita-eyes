"""Literal per-panel audit of the trie search and frozen reserve."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def unrestricted(key,eyes):
    deck=key.copy()
    heads=[]
    for x in eyes:
        h=deck.index(x)
        heads.append(h)
        j=(h+33)%83
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[75:]+deck[:75]
    return heads


def audit(case,data):
    key=case["key"]
    assert sorted(key)==list(range(83))
    seen={}
    for n,a in data.items():
        word=unrestricted(key,a)
        limit=case["limits"][n]
        for i,h in enumerate(word[:limit]):
            assert seen.setdefault(tuple(a[:i+1]),h)==h
        first=next((i for i,h in enumerate(word) if h>=41),len(a))
        check=dict(first=first,training_illegal=sum(h>=41 for h in word[:limit]),
                   reserve_illegal=sum(h>=41 for h in word[limit:]))
        assert check==case["status"][n]
    illegal=[h for h in seen.values() if h>=41]
    assert case["illegal"]==len(illegal)
    assert case["distance"]==sum(min(h-40,83-h) for h in illegal)
    return len(seen)


def common(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    path=HERE/"result.json"
    raw=json.loads(path.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in raw["hashes"].items())
    results={}
    for name,case in raw["cases"].items():
        start=int(name[3])
        data=case.get("data") or {n:a[start:] for n,a in rows.items()}
        if "data" in case:
            for a,b in combinations(rows,2):
                assert common(rows[a][start:],rows[b][start:])==common(data[a],data[b])
            for a in data.values():
                assert all(h<41 for h in unrestricted(case["truth"],a))
        assert case["limits"]=={n:2*len(a)//3-start for n,a in rows.items()}
        for trial in case["trials"]:
            assert audit(trial|{"limits":case["limits"]},data)==trial["stages"][-1][2]
        selected=min(range(len(case["trials"])),key=lambda i:4*case["trials"][i]["illegal"]
                     +0.08*case["trials"][i]["distance"])
        assert case["selected"]==selected
        r=case["trials"][selected]
        results[name]=dict(edges=r["stages"][-1][2],illegal=r["illegal"],stages=r["stages"],
                           prefix={n:s["first"] for n,s in r["status"].items()},
                           reserve_illegal=sum(s["reserve_illegal"] for s in r["status"].values()))
        print(name,results[name])
    paths=(source,path,Path(__file__))
    out=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                    for p in paths})
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
