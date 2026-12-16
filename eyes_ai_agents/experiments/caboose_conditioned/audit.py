"""Audit Euler controls and repetition scores with explicit pair equality."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ANCHORS = (("E1",40),("E1",68),("W1",40),("W1",70),("E2",45),("E2",80))


def audit_scores(rows, copies, expected):
    cases = [(None,0,0),*product(sorted({n for n,s in copies}),range(9,21),range(1,4))]
    assert len(cases)==expected["n"]
    best = (-1,0)
    winners = []
    for panel,gap,size in cases:
        positions = [[s+i+size*(n==panel and i>=gap) for i in range(24)] for n,s in copies]
        arrays = [[rows[n][i] for i in p] for (n,s),p in zip(copies,positions,strict=True)]
        known = []
        for i in range(24):
            previous = [[j for j in range(i) if row[i]==row[j]] for row in arrays]
            if previous.count(previous[0]) != len(arrays):
                break
            if i>=9 and previous[0]:
                known.append([previous[0][0],i])
        else:
            i=24
        score = len(known),i
        result = dict(gap=[panel,gap,size],length=i,repeat=known)
        if panel is None:
            assert result==expected["no_gap"]
        if score>best:
            best,winners=score,[result]
        elif score==best:
            winners.append(result)
    assert list(best)==expected["score"] and winners==expected["winners"]


def repeated(rows):
    positions = {}
    for n,a in rows.items():
        for i,gram in enumerate(zip(a,a[1:],a[2:],a[3:])):
            positions.setdefault(gram,[]).append((n,i))
    return {g:p for g,p in positions.items() if len(p)>1}


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    expected=json.loads((HERE/"result.json").read_bytes())
    controls=json.loads((HERE/"controls.json").read_bytes())
    assert sum(map(len,rows.values()))==1036 and len(controls)==128
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in expected["hashes"].items())
    motifs=repeated(rows)
    views=set()
    first_repeat=0
    shifted=Counter()
    for control,scored in zip(controls,expected["controls"],strict=True):
        c=control["full"]
        assert scored["seed"]==control["seed"] and 1<=control["attempt"]<=32
        assert repeated(c)==motifs
        for n,x in rows.items():
            y=c[n]
            assert Counter(x)==Counter(y)
            assert Counter(zip(x,x[1:]))==Counter(zip(y,y[1:]))
            assert x[:4]==y[:4] and x[-1]==y[-1]
        for n,i in ANCHORS:
            assert c[n][i:i+9]==rows[n][i:i+9]
        four = ANCHORS[2:]
        views.add(tuple(tuple(c[n][s+9:s+27]) for n,s in four))
        if all(c[n][s+10]==c[n][s+1] for n,s in four):
            first_repeat+=1
        shifted[tuple(c[n][s+12+2*(n=="W1")]==c[n][s+17+2*(n=="W1")]
                      for n,s in four)]+=1
        for name,anchors in (("four",four),("six",ANCHORS)):
            audit_scores(c,anchors,scored["results"][name])
    for name,anchors in (("four",ANCHORS[2:]),("six",ANCHORS)):
        audit_scores(rows,anchors,expected["actual"][name])
    print("PASS controls, repeated motifs at exact positions, and all selection budgets.")
    print("Unique four-copy views",len(views),"retain first repeat",first_repeat,
          "retain second in every copy",shifted[(True,True,True,True)])


if __name__=="__main__":
    main()
