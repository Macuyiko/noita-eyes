from hashlib import sha256
from itertools import product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
w = rows["W1"]
data = {}
for t in (60,61,90,91):
    p = max(j for j in range(t) if w[j]==w[t])
    last = {max(j for j in range(p+1,t) if w[j]==v) for v in set(w[p+1:t])}
    data[t] = p,last
assert {t:(p,len(s)) for t,(p,s) in data.items()} == {
    60:(24,27),90:(20,44),61:(27,25),91:(26,43)}
assert 27+44<82 and 25+43<82
diff = {j:int(j in data[91][1])-int(j in data[61][1])-
           int(j in data[90][1])+int(j in data[60][1]) for j in range(92)}
assert {i:n for i,n in diff.items() if n} == {27:1,60:-1,90:1}
values = []
for a,b in product((0,1),repeat=2):
    residual = 18*(1-b)-17*(1-a)-b
    assert residual
    values.append([a,b,residual])
paths = (source,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"audit.json").write_text(json.dumps(dict(residuals=values,hashes=hashes),indent=2)+"\n")
print("PASS: raw set cancellation and four nonzero residuals",values)
