import hashlib
import itertools
import json
import random
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"landing_skip_count_controls"
control = runpy.run_path(str(PRIOR/"check.py"))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_metrics(rows,windows,ring=None):
    result = []
    q = None if ring is None else {v:i for i,v in enumerate(ring)}
    for a,b in windows:
        x,y = rows[a[0]][a[1]:a[2]],rows[b[0]][b[1]:b[2]]
        matched = {(i,j) for i,j in itertools.combinations(range(len(x)),2) if x[i]==x[j]}
        exact = matched == {(i,j) for i,j in itertools.combinations(range(len(y)),2) if y[i]==y[j]}
        offsets = [] if q is None else [(q[r]-q[l])%83 for l,r in zip(x,y,strict=True)]
        relation = 0
        if offsets and all(offsets[i]==offsets[i-2] for i in range(2,len(offsets))):
            relation = 2 if offsets[0]==offsets[1] else 1
        keys = lambda seq:len(set(seq))
        result.append([int(exact),len(x)-keys(x),len(y)-keys(y),len(x[::2])-keys(x[::2]),
                       len(x[1::2])-keys(x[1::2]),sum((i-j)%2 for i,j in matched) if exact else 0,relation])
    return result


def drift_checks(path):
    report = read(path)
    for rel,digest in report["hashes"].items():
        assert sha(ROOT/rel)==digest
    answer = []
    windows = read(HERE.parent/"landing_skip_translation_states/result.json")["cases"]
    sources = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    corpus = read(ROOT/"data/corpus.json")["full"]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    for case,window_case,rows in zip(report["cases"],windows,[s["rows"] for s in sources]+[corpus],strict=True):
        expected = []
        for w in window_case["windows"]:
            group = w["policy"]
            a,b = w["cells"]
            columns = list(zip(rows[a[0]][a[1]:a[2]],rows[b[0]][b[1]:b[2]],strict=True))
            by_raw = {tuple(t["cells"][0]):j for j,t in enumerate(ties) if t["policy"]==group}
            for i,j in itertools.combinations(range(len(columns)),2):
                if columns[i]==columns[j] and (i-j)%2:
                    chains = [[by_raw[a[0],a[1]+k] for k in range(i+2,j,2)],
                              [by_raw[a[0],a[1]+k] for k in range(i+3,j+1,2)]]
                    expected.append(dict(window=group,offsets=[i,j],label_pair=list(columns[i]),chains=chains))
        assert expected==case["obligations"]
        for output in case["cases"]:
            window = output["translated"]
            chosen = set(output["skipped"])
            for t,(a,b) in zip(ties,case["flags"],strict=True):
                if t["policy"]==window:
                    assert (a in chosen)==(b in chosen)
                else:
                    assert not (a in chosen and b in chosen)
            groups = []
            for o in case["obligations"]:
                i,j = o["offsets"]
                assert (j-i)%2 and j-i>=3
                if o["window"]==window:
                    continue
                for part in o["chains"]:
                    def bit(k):
                        a,b = case["flags"][k]
                        return (a in chosen)!=(b in chosen)
                    groups.append({m for k in part for m in case["flags"][k] if m is not None})
                    assert any(bit(k) for k in part)
            assert all(chosen & set(variables) in [set(x) for x in masks] for variables,masks in case["tables"])
            bound = int(output["lower_bound"])
            assert bound==len(chosen)
            packing = next(t for t in itertools.combinations(groups,bound)
                           if len(set().union(*t))==sum(map(len,t)) and all(t))
            answer.append(dict(translation=window,minimum=bound,disjoint_supports=[sorted(p) for p in packing]))
    return answer


def main():
    path = HERE/"result.json"
    report = read(path)
    for rel,digest in report["hashes"].items():
        assert sha(ROOT/rel)==digest
    prior = read(PRIOR/"result.json")
    rows = read(ROOT/"data/corpus.json")["full"]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    books = read(HERE.parent/"landing_skip_near_maximum/result.json")["books"]
    k,zero = control["data_shape"](rows,ties)
    observed = audit_metrics(rows,report["windows"])
    assert observed==report["observed"]
    counts = []
    for i,(r,p) in enumerate(zip(report["profiles"],prior["profiles"],strict=True)):
        rng = random.Random(p["generator_seed"])
        joint = joint7 = 0
        for (skip,summary), old in zip(r["records"],p["records"],strict=True):
            exact,source = control["run_one"](rows,k,zero,books,i,rng.getrandbits(64),True)
            assert exact==old and skip==old[0]
            calc = audit_metrics(source["rows"],report["windows"],source["ring"])
            assert calc==summary
            joint += all(x[0] for x in calc)
            joint7 += skip>=7 and all(a[0] and a[1]>=b[1] for a,b in zip(calc,observed,strict=True))
        assert joint==r["counts"]["joint"]["iso"] and joint7==r["counts"]["joint"]["rich_with_ge7"]
        counts.append(dict(all_three=joint,rich_with_seven=joint7))
    drift=HERE/"drift.json"
    receipts=dict(status="PASS",regenerated=4*8192,counts=counts,drift=drift_checks(drift),
                  result_sha256=sha(path),drift_sha256=sha(drift),checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(receipts,indent=2)+"\n",encoding="ascii")
    print([(c["translation"],c["minimum"]) for c in receipts["drift"]],counts)


if __name__=="__main__":
    main()
