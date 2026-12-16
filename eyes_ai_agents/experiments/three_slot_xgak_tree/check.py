import hashlib
import itertools
import json
from collections import Counter

from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def equality(row):
    named = {}
    for a in row:
        if a not in named:
            named[a] = len(named)
    return tuple(named[a] for a in row)


def updates(third):
    diagrams = []
    for i,z in enumerate(third):
        a,b = 2*i+1,2*i+2
        assert z not in (a,b) and 0<=z<83
        key = list(range(83))
        key[b],key[a],key[z] = a,z,b
        diagrams.append(key)
    for i,z in enumerate(third):
        seen = {i}
        while z:
            parent = (z-1)//2
            assert parent not in seen
            seen.add(parent)
            z = third[parent]
    return diagrams


def replay(word,perm,deck=tuple(range(83))):
    cells = []
    state = deck
    for token in word:
        cells.append(state[2*token+1])
        state = tuple(state[a] for a in perm[token])
    return cells


def check_source(source,chart,raw):
    perm = updates(chart)
    assert len(perm)==41
    for u in range(41):
        assert perm[u].index(2*u+1)==2*u+2
    for label,body in source["rows"].items():
        assert body[:3]==raw[label][:3] and len(body)==len(raw[label])
        assert replay(source["inputs"][label],perm,source["decks"][label])==body[3:]
    code_hash = hashlib.sha256(bytes(chart)).hexdigest()
    return dict(key_sha256=code_hash,source_sha256=hashlib.sha256(bytes(
        a for ln in source["rows"].values() for a in ln)).hexdigest(),
        input_sha256=hashlib.sha256(bytes(a for word in source["inputs"].values()
                                         for a in word)).hexdigest())


def tabulate(rows):
    return Counter(equality(row[a:a+k]) for row in rows.values()
                   for k in range(3,11) for a in range(3,len(row)-k+1))


def check_shapes(records,rows,chart_provider):
    expectation = tabulate(rows)
    assert expectation == {tuple(x["shape"]):x["count"] for x in records}
    for entry in records:
        p,a,b = entry["site"]
        shape = tuple(entry["shape"])
        assert shape==equality(rows[p][a:b]) and entry["status"]=="SAT"
        assert equality(replay(entry["word"],updates(chart_provider(entry))))==shape


def near(side):
    return [3 if side=="head" else 4]+[0]*40


def main():
    parts = (HERE/"result.json",HERE/"near_star.json",HERE/"return_words.json")
    local,star,anchored = map(read,parts)
    raw = read(CORPUS)["full"]
    assert all(sha(ROOT/path)==digest for path,digest in local["hashes"].items())
    for product in (star,anchored):
        assert all(sha((CORPUS.parent if path==CORPUS.name else HERE)/path)==digest
                   for path,digest in product["hashes"].items())
    sources = []
    triples = 0
    for trial in local["cases"]:
        src = trial["source"]
        rows = src["rows"] if src else raw
        check_shapes(trial["cases"],rows,lambda x:x["third"]+[0]*(41-len(x["third"])))
        if not src:
            continue
        chart = src["third"]
        sources.append(check_source(src,chart,raw))
        perm = updates(chart)
        for u,v,w in itertools.product(range(41),repeat=3):
            direct = perm[u][perm[v][2*w+1]]==2*u+1
            criterion = (v==w and chart[v]==2*u+2) or (u==v and chart[v]==2*w+1)
            assert direct==criterion
            triples += 1
    for trial in star["cases"]:
        src = trial["source"]
        rows = src["rows"] if src else raw
        for group in trial["cases"]:
            chart = near(group["side"])
            check_shapes(group["results"],rows,lambda x:chart)
            if src:
                sources.append(check_source(src,chart,raw))
    returns = [(p,i) for p,r in raw.items() for i in range(3,len(r)-2)
               if r[i]==r[i+2]]
    for group in anchored["cases"]:
        src = group["source"]
        rows = src["rows"] if src else raw
        chart = near(group["side"])
        if src:
            sources.append(check_source(src,chart,raw))
        else:
            assert [(p,a+7) for p,a,b in (r["site"] for r in group["checks"])]==returns
        for entry in group["checks"]:
            p,a,b = entry["site"]
            assert b-a==17 and rows[p][a+7]==rows[p][a+9]
            word, = (x["word"] for x in entry["attempts"] if x["status"]=="SAT")
            assert equality(rows[p][a:b])==tuple(entry["shape"])
            assert equality(replay(word,updates(chart)))==tuple(entry["shape"])
            assert word[7:10] == ([0,0,1] if group["side"]=="head" else [1,0,0])
    a,b = (raw[p] for p in ("E1","W1"))
    assert a[3:25]==b[3:25] and a[25]!=b[25]
    partial = {x:y for x,y in zip(a[33:50],b[33:50],strict=True)}
    required = sorted(set().union(*({x,y} for x,y in partial.items() if x!=y)))
    assert required==star["prehistory"]["moves"] and len(required)==7
    report = dict(status="PASS",triple_oracles=triples,returns=returns,required_stutter_moves=required,
                  controls=sources,hashes={p.name:sha(p) for p in (*parts,Path(__file__))})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(returns,required,triples,len(sources))


if __name__=="__main__":
    main()
