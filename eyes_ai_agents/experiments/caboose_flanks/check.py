import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/caboose_flanks/result.json",
         "experiments/caboose_flanks/four.json","experiments/caboose_flanks/CONTINUATION_PLAN.md",
         "experiments/caboose_flanks/check.py"]
rows = json.loads((root/files[0]).read_bytes())["full"]
for report_path in files[1:3]:
    report = json.loads((root/report_path).read_bytes())
    for p,h in report["hashes"].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
f = json.loads((root/files[1]).read_bytes())
for pair in f["pairs"]:
    n,t = pair["left"]
    m,u = pair["right"]
    seeds = list(zip(rows[n][t:t+9],rows[m][u:u+9],strict=True))
    for case in pair["cases"]:
        for i,(a,b,x,y,status) in enumerate(case["cells"]):
            s,v = case["skip"]
            if case["side"]=="left":
                assert (a,b)==(t-1-s-i,u-1-v-i)
            else:
                assert (a,b)==(t+9+s+i,u+9+v+i)
            assert (x,y)==(rows[n][a],rows[m][b])
            expected = "hit" if (x,y) in seeds else "conflict" if any(x==p or y==q for p,q in seeds) else "free"
            assert status==expected
        stop = next((i for i,c in enumerate(case["cells"]) if c[-1]=="conflict"),len(case["cells"]))
        assert stop==case["compatible"]
        assert sum(c[-1]=="hit" for c in case["cells"][:stop])==case["hits"]

r = json.loads((root/files[2]).read_bytes())
targets = []
for case in r["results"]:
    seqs = []
    for c in case["copies"]:
        n = c["panel"]
        s = c["anchor"]
        skip = case["size"] if n==case["panel"] else 0
        boundary = s+case["start"]
        expected = (list(range(s,boundary))+list(range(boundary+skip,len(rows[n]))))[:21]
        assert expected==c["raw"]
        seqs.append([rows[n][i] for i in expected])
    first = next((k for k in range(21) if any(
        len({seq[i]==seq[k] for seq in seqs})!=1 for i in range(k))),21)
    assert first==case["match"]
    if first==21:
        targets.append(case)
assert [(c["panel"],c["start"],c["size"]) for c in targets]==[("W1",11,2),("W1",12,2)]
continuation = []
for case in targets:
    tail = [rows[c["panel"]][c["raw"][-1]+1:] for c in case["copies"]]
    head = [[rows[c["panel"]][i] for i in c["raw"]] for c in case["copies"]]
    events = []
    for k,new in enumerate(zip(*tail),21):
        known = [h.index(v) if v in h[:21] else None for h,v in zip(head,new,strict=True)]
        prior = [h.index(v) if v in h else None for h,v in zip(head,new,strict=True)]
        events.append(dict(offset=k,eyes=new,frozen=known,roles=prior))
        if len(set(prior))>1:
            break
        for h,v in zip(head,new,strict=True):
            h.append(v)
    deleted = [[c["panel"],c["anchor"]+case["start"],c["anchor"]+case["start"]+2]
               for c in case["copies"] if c["panel"]=="W1"]
    continuation.append(dict(boundary=case["start"],deleted=deleted,events=events))
print("PASS 210 flank probes, 73 gap cases and candidate continuations",continuation)
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"continuation.json").write_text(json.dumps(dict(hashes=hashes,cases=continuation),indent=2)+"\n")
