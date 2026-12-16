"""Verify the marker scan using explicit augmented columns and stable sorting."""

from itertools import product
import json
from pathlib import Path

from run import CORPUS, HERE, collations, sha


def inverse(row, chart, marker_rank, bias):
    h = row[0] - bias
    if not 0 <= h < len(row):
        return None
    body = row[1:]
    L = body[:h]+[-1]+body[h:]
    # A half unit separates the marker from all ordinary ranks.
    keys = [2*marker_rank-1 if x==-1 else 2*chart[x] for x in L]
    next_index = [0]*len(L)
    for f,r in enumerate(sorted(range(len(L)),key=keys.__getitem__)):
        next_index[r] = f
    r = next_index[h]
    symbols = []
    while r!=h:
        symbols.append(L[r])
        r = next_index[r]
    if len(symbols)!=len(body):
        return None
    return symbols[::-1]


def controls(plants, charts):
    hashes, reserve = {}, 0
    for p in plants:
        c,s,b = p["key"]
        for i,(row,truth) in enumerate(zip(p["rows"],p["truth"])):
            assert inverse(row,charts[c],s,b)==truth
            # Reconstruct the column directly from sorted rotations too.
            text = (-1,*truth)
            key = lambda x: 2*s-1 if x==-1 else 2*charts[c][x]
            indexed = [(tuple(map(key,text[k:]+text[:k])),text[k-1]) for k in range(len(text))]
            last = [x for _,x in sorted(indexed)]
            h = row[0]-b
            assert last[h]==-1 and last[:h]+last[h+1:]==row[1:]
            if i>=7:
                reserve += len(truth)
        hashes[p["seed"]] = sha(json.dumps([charts[c],s,b],separators=(",",":")).encode())
    return hashes,reserve


def verify_scope(rows, charts, receipt):
    live = []
    counts = [[0]*9 for _ in range(2)]
    for c, chart in enumerate(charts):
        for s,b in product(range(84),range(2)):
            count = 0
            for row in rows:
                if inverse(row,chart,s,b) is None:
                    break
                count += 1
            else:
                live.append([c,s,b])
            for i in range(count):
                counts[b][i] += 1
    assert counts == receipt["counts"]
    assert sorted(live) == sorted(receipt["complete"])


def main():
    report = json.loads((HERE/"result.json").read_bytes())
    packed = CORPUS.read_bytes()
    assert report["corpus_sha256"] == sha(packed)
    assert report["source_sha256"] == sha((HERE/"run.py").read_bytes())
    rows = list(json.loads(packed)["full"].values())
    assert sum(map(len,rows)) == 1036
    charts = collations()
    assert len(charts)*168==report["budget"]
    assert len(charts)==len(set(charts))
    assert sha(json.dumps(charts).encode())==report["chart_sha256"]
    lookup = {int(k):v for k,v in report["substitution"].items()}
    renamed = [[lookup.get(x,x) for x in row] for row in rows]
    assert sorted(lookup.get(i,i) for i in range(83))==list(range(83))
    assert [row[:3] for row in renamed]==[row[:3] for row in rows]
    for name,data in (("eyes",rows),("renamed",renamed)):
        verify_scope(data,charts,report["results"][name])
        assert not report["results"][name]["complete"]
    for plant in report["plants"]:
        verify_scope(plant["rows"],charts,plant["fit"])
        assert plant["fit"]["complete"] == [plant["key"]]
        assert sum(c[6] for c in plant["fit"]["counts"])==1
    hashes, reserve = controls(report["plants"],charts)
    assert reserve==464
    result=dict(status="PASS", tested_descriptions=4*report["budget"], reserve=reserve,
                result_sha256=sha((HERE/"result.json").read_bytes()),
                audit_sha256=sha(Path(__file__).read_bytes()), key_sha256=hashes)
    (HERE/"audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
