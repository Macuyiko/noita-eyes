import hashlib
import json
import re
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N927 = HERE.parent/"suffix_ring_jump"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independently_select(rows,windows):
    result = []
    for g,(a,p,b,q,width) in enumerate(windows):
        for i in range(2,width):
            result.append(dict(policy=g,cells=[[a,p+i],[b,q+i]],
                left=rows[a][p+i-2:p+i+1],right=rows[b][q+i-2:q+i+1]))
    return result


def main():
    saved = read(HERE/"result.json")
    for p,h in saved["hashes"].items():
        assert sha(ROOT/p)==h
    physical = runpy.run_path(str(HERE.parent/"suffix_ring_policy_subsets/check.py"))["physical"]
    independent_bounds = runpy.run_path(str(HERE.parent/"suffix_ring_boundary/check.py"))["independent_bounds"]
    windows = read(N927/"result.json")["windows"]
    sources = read(N927/"sources.json")
    raw = read(ROOT/"data/corpus.json")["full"]
    equations = independently_select(raw,windows)
    assert equations==saved["retained"] and len(equations)==93 and sum(map(len,raw.values()))==1036
    assert independent_bounds(equations)==saved["bounds"]
    for source,controls,key_hash in zip(sources,saved["controls"],saved["source_key_hashes"],strict=True):
        e = independently_select(source["rows"],windows)
        assert hashlib.sha256(bytes(source["ring"])).hexdigest()==key_hash
        assert independent_bounds(e)==controls["bounds"]
        for method in ["arithmetic","centered"]:
            record = controls[method]
            assert record["status"]=="OPTIMAL"
            ring = record["ring"] if method=="arithmetic" else record["rank"]
            scores,support = physical(source["rows"],ring,e)
            assert scores==[30,31,32] and support>0
    masks = sorted({c for eq in equations for word in [eq["left"],eq["right"]] for c in word})
    items = []
    for case in saved["outcomes"]:
        name = case["label"]
        assert case == read(HERE/(name+".json"))
        assert case["active_labels"]==(len(masks) if name=="deleted_rank" else 83)
        path = HERE/(name+".log")
        assert case["log_sha256"]==sha(path)
        log = path.read_text(encoding="utf8")
        start = re.search(r"Starting search at\s+([0-9.]+)s",log)
        assert "num_search_workers: 16" in log and re.search(r"status:\s+"+case["status"]+r"\b",log)
        record = dict(label=name,status=case["status"],search_started=float(start[1]) if start else None,
                      branches=case["branches"],conflicts=case["conflicts"])
        if "ring" in case:
            ring = case["ring"]
            scores,support = physical(raw,ring,equations)
            assert scores==[30,31,32] and support==case["input_support"]
            if name=="deleted_rank":
                a,b,c = masks[:3]
                assert ring[0]==a and ring.index(b)<ring.index(c)
            else:
                assert ring[0]==0
            record.update(scores=scores,input_support=support)
        items.append(record)
    audit = dict(status="PASS",native_results=items,total_ties=93,bounded_pairs=len(saved["bounds"]),
                 result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__=="__main__":
    main()
