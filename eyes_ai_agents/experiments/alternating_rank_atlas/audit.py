"""Replay physical keys and check the joint minimum by affine subset classes."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json

from run import CORPUS, HERE, P, atlas, sha


def replay_plant(plant, fit, charts):
    a,b,r = fit["key"]
    assert plant["keys"][0] == fit["key"] and plant["phases"] == fit["phases"]
    assert sorted(plant["palette"]) == fit["support"] and fit["width"] == 37
    reserve = 0
    for row,codes,offset,cut in zip(plant["rows"],plant["codes"],fit["phases"],plant["cuts"]):
        for t in range(1,len(row)):
            phase = (t+offset)%2
            out,source,slope = plant["keys"][phase]
            assert (charts[out][row[t]]-slope*charts[source][row[t-1]])%P == codes[t-1]
            if t >= cut and phase == 0:
                recovered = (charts[a][row[t]]-r*charts[b][row[t-1]])%P
                assert recovered == codes[t-1]
                reserve += 1
    return reserve


def used_split(rows, skip, charts):
    catalogue = [[] for i in range(512)]
    for chart in charts:
        panel_edges = [[set(),set()] for row in rows]
        for panel,row in enumerate(rows):
            for t in range(skip+1,len(row)):
                panel_edges[panel][t%2].add((chart[row[t]]-chart[row[t-1]])%P)
        bits = [[sum(1<<u for u in bucket) for bucket in panels] for panels in panel_edges]
        choices = [0]
        for even,odd in reversed(bits):
            choices = [pair for old in choices for pair in (old|even,old|odd)]
        for i, value in enumerate(choices):
            catalogue[i].append(value)
    return catalogue


def canonical(points):
    images = []
    for a,b in combinations(points,2):
        r = pow((b-a)%P,-1,P)
        image = tuple(sorted((r*(x-a))%P for x in points))
        images.append(image)
        images.append(tuple(sorted((1-x)%P for x in image)))
    return min(images)


def affine_classes(masks, wanted):
    universe = (1<<P)-1
    classes = set()
    for m in set(masks):
        complement = universe^m
        assert complement&1
        if complement.bit_count() >= wanted:
            others = [i for i in range(1,P) if (complement>>i)&1]
            classes.update(canonical((0,*points)) for points in combinations(others,wanted-1))
    return classes


def physical(rows, skip, charts, case):
    lam,tau = case["affine"]
    a,b = [charts[i] for i in case["indexes"]]
    rank = [a,b]
    inv = [{x:i for i,x in enumerate(q)} for q in rank]
    support = set(range(P))-set(case["unused"])
    assert len(support) == case["width"] and {0,tau}.isdisjoint(support)
    recovered = Counter()
    for i,row in enumerate(rows):
        offset = (case["mask"]>>i)&1
        for t in range(skip+1,len(row)):
            f = (t+offset)%2
            before,after = row[t-1:t+1]
            raw = (rank[f][after]-rank[f][before])%P
            u = raw if f == 0 else (lam*raw+tau)%P
            recovered[u] += 1
            local = u if f == 0 else ((u-tau)*pow(lam,-1,P))%P
            assert inv[f][(rank[f][before]+local)%P] == after
            assert inv[f][(rank[f][after]-local)%P] == before
    assert support == set(recovered) and sum(recovered.values()) == 1036-9*(skip+1)
    return sha256(json.dumps([rank,case["mask"],case["affine"],sorted(support)]).encode()).hexdigest()


def main():
    full = list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,full)) == 1036
    report = json.loads((HERE/"result.json").read_bytes())
    joint = json.loads((HERE/"joint.json").read_bytes())
    assert joint["first_pass_sha256"] == sha(HERE/"result.json")
    assert joint["source_sha256"] == sha(HERE/"joint.py")
    assert report["hashes"] == dict(corpus=sha(CORPUS),run=sha(HERE/"run.py"),
                                    scan=sha(HERE/"scan.cpp"),binary=sha(HERE/"scan"))
    charts,_ = atlas()
    assert len(charts) == len(set(charts)) == report["chart_count"]
    assert sha256(json.dumps(charts).encode()).hexdigest() == report["chart_sha256"]
    assert all(q[:2] == (0,1) and set(q) == set(range(P)) for q in charts)
    reserves = [replay_plant(p,report["cases"][str(p["seed"])],charts) for p in report["plants"]]
    results = {}
    for tag, fit in joint["cases"].items():
        kind,s = tag.split("_")
        skip = int(s)
        rows = full if kind == "actual" else [[report["renamed"][x] for x in row] for row in full]
        catalogue = used_split(rows,skip,charts)
        assert len(charts) == report["cases"][tag]["passing"]
        assert min(m.bit_count() for row in catalogue[::2] for m in row) == report["cases"][tag]["width"]
        # Check all tighter widths at once. If W-1 is infeasible, so is every
        # smaller width. Both affine subsets include the phase's blocked zero.
        excluded = P-fit["width"]+1
        for mask in range(0,512,2):
            left = affine_classes(catalogue[mask],excluded)
            if left:
                assert left.isdisjoint(affine_classes(catalogue[511^mask],excluded))
        results[tag] = dict(width=fit["width"], key_sha256=physical(rows,skip,charts,fit))
    receipt = dict(status="PASS", results=results, reserves=reserves,
                   phase_descriptions=len(charts)**2*(P-1), joint_sha256=sha(HERE/"joint.json"),
                   audit_sha256=sha(HERE/"audit.py"))
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))


if __name__ == "__main__":
    main()
