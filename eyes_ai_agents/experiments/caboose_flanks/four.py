from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/caboose_origin_certificate/result.json",
         "experiments/caboose_flanks/result.json","experiments/caboose_flanks/FOUR_PLAN.md",
         "experiments/caboose_flanks/four.py"]
corpus,anchors = [json.loads((root/p).read_bytes()) for p in files[:2]]
rows = corpus["full"]
assert sum(map(len,rows.values()))==1036
copies = [tuple(c["cell"]) for c in anchors["anchors"] if c["cell"][0] in ("W1","E2")]
assert len(copies)==4


def signature(seq):
    return [seq.index(v) for v in seq]


def evaluate(panel,start,size):
    items = []
    for n,t in copies:
        raw = [t+k+(size if n==panel and k>=start else 0) for k in range(21)]
        seq = [rows[n][i] for i in raw]
        items.append(dict(panel=n,anchor=t,raw=raw,signature=signature(seq)))
    length = next((k for k,x in enumerate(zip(*(c["signature"] for c in items),strict=True))
                   if len(set(x))>1),21)
    return dict(panel=panel,start=start,size=size,match=length,copies=items)


results = [evaluate(None,0,0)]
results.extend(evaluate(n,t,k) for n,t,k in itertools.product(("W1","E2"),range(9,21),range(1,4)))
print("cases",len(results),"counts",Counter(x["match"] for x in results))
print("best",[(x["panel"],x["start"],x["size"],x["match"]) for x in results if x["match"]==max(r["match"] for r in results)])
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"four.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
