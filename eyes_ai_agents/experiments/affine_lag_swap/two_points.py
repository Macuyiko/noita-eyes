import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/affine_lag_swap/TWO_POINT_PLAN.md","experiments/affine_lag_swap/two_points.py"]
rows = json.loads((root/files[0]).read_bytes())["full"]
policies = json.loads((root/files[1]).read_bytes())["policies"]
assert sum(map(len,rows.values()))==1036


def ancestor(row,t,lag):
    value = row[t]
    for k in range(t-1,lag,-1):
        a,b = row[k],row[k-lag]
        if value == a:
            value = b
        elif value == b:
            value = a
    return value


result = []
a,b = rows["E1"],rows["W1"]
for lag,start,mid,end in [(1,30,31,33),(2,30,31,33),(3,37,39,46),(4,37,39,46)]:
    assert a[start:end]==b[start:end]
    assert a[1:start].count(27)%2==b[1:start].count(27)%2
    for p in policies:
        if p["name"] in ("full139","P4","P4_data"):
            for t in (start,mid,end):
                assert any(["E1",t-1] in g and ["W1",t-1] in g for g in p["groups"])
    x,y,z = [ancestor(a,t,lag) for t in (start,mid,end)]
    u,v,w = [ancestor(b,t,lag) for t in (start,mid,end)]
    assert x==u and y==v and x!=y and z!=w
    result.append(dict(lag=lag,reads=[start,mid,end],anchors=[x,y],collision=[z,w]))
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"two_points.json").write_text(json.dumps(dict(hashes=hashes,cases=result),indent=2)+"\n")
print(result)
