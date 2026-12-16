import hashlib
import itertools
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def routes(directions, gray):
    if not directions:
        return [()]
    lower = routes(directions[1:],gray)
    output = []
    for i,d in enumerate(directions[0]):
        suffix = lower[::-1] if gray and i%2 else lower
        output.extend((d,*tail) for tail in suffix)
    return output


def inventory():
    family = set()
    for labels in itertools.permutations(range(5)):
        for weights in itertools.permutations((25,5,1)):
            for flips in itertools.product([0,1],repeat=3):
                digits = [labels[::-1] if f else labels for f in flips]
                for gray in [False,True]:
                    path = [sum(a*b for a,b in zip(parts,weights)) for parts in routes(digits,gray)]
                    assert sorted(path)==list(range(125))
                    ring = [x for x in path if x<83]
                    q = ring.index(0)
                    view = tuple(ring[q:]+ring[:q])
                    family.add(min(view,view[:1]+view[:0:-1]))
    return sorted(family)


def full_scores(rows, eqs, family):
    tests = [(e["policy"],*[rows[name][t-2:t+1] for name,t in e["cells"]]) for e in eqs]
    maxima = [0,0,0]
    joint = -1
    best = []
    h3 = set()
    top_h3 = -1
    for ring in family:
        ranks = {c:i for i,c in enumerate(ring)}
        def code(word):
            start,omitted,end = map(ranks.__getitem__,word)
            arc = (end-start)%83
            return arc - int(0<(omitted-start)%83<arc)
        scores = [0,0,0]
        for g,a,b in tests:
            if code(a)==code(b):
                scores[g]+=1
        maxima = [max(x,y) for x,y in zip(maxima,scores)]
        count = sum(scores)
        if count>joint:
            joint = count
            best = []
        if count==joint:
            best.append(dict(ring=list(ring),scores=scores))
        if scores[2]>top_h3:
            h3.clear()
            top_h3 = scores[2]
        if scores[2]==top_h3:
            h3.add(tuple(scores[:2]))
    return dict(max_each=maxima,joint_max=joint,maximizers=best,
                h3_maximizer_other_scores=[list(x) for x in sorted(h3)])


def main():
    saved = read(HERE/"result.json")
    for name,digest in saved["hashes"].items():
        assert sha(ROOT/name)==digest
    all_rings = inventory()
    assert saved["distinct_orders"]==len(all_rings)==2880
    assert hashlib.sha256(b"".join(bytes(ring) for ring in all_rings)).hexdigest()==saved["orders_sha256"]
    rows = read(ROOT/"data/corpus.json")["full"]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    sources = read(HERE/"sources.json")
    physical = runpy.run_path(str(HERE.parent/"suffix_ring_policy_subsets/check.py"))["physical"]
    records = []
    for i,(case,sample) in enumerate(zip(saved["results"],[s["rows"] for s in sources]+[rows],strict=True)):
        assert sum(map(len,sample.values()))==1036
        independently = full_scores(sample,ties,all_rings)
        assert all(case[k]==v for k,v in independently.items())
        if i<2:
            root = sources[i]["ring"]
            assert root==case["maximizers"][0]["ring"] and len(case["maximizers"])==1
            assert hashlib.sha256(bytes(root)).hexdigest()==sources[i]["ring_sha256"]
        for winner in case["maximizers"]:
            scores,support = physical(sample,winner["ring"],ties)
            assert scores==winner["scores"]
        records.append(dict(best=case["joint_max"],per_alignment=case["max_each"],
                           maximum_rings=len(case["maximizers"]),h3_other=case["h3_maximizer_other_scores"],
                           first_witness_support=physical(sample,case["maximizers"][0]["ring"],ties)[1]))
    audit = dict(status="PASS",records=records,result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__=="__main__":
    main()
