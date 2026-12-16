from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
for p,h in saved["hashes"].items():
    assert sha256((root/p).read_bytes()).hexdigest()==h
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
expected = [(name,i,i+lag) for name,row in raw.items() for i in range(1,len(row))
            for lag in (2,3) if i+lag<len(row) and row[i]==row[i+lag]]
assert len(expected)==14
for mode,result in saved["results"].items():
    reads = {(name,t):r for name,t,r in result["read"]}
    assert set(map(tuple,result["windows"]))==set(expected)
    active = sorted(set(reads.values()))
    assert all((b-a)%83>=4 for a,b in zip(active,active[1:]+active[:1]))
    for name,p,t in expected:
        left = list(range(83))
        right = list(range(83))
        token = reads[name,p]
        for j in range(p,t+1):
            idx = right.index(reads[name,j])
            output = left[idx]
            left = left[idx:]+left[:idx]
            left.insert(41,left.pop(1))
            right = right[idx+1:]+right[:idx+1]
            right.insert(82,right.pop(2))
        assert output==token
    print(mode,"PASS literal repeats")

for name,row in raw.items():
    assert all(row[i]!=row[i+2] or row[i+1]!=row[i+3] for i in range(1,len(row)-3))
print("PASS: no ABAB body motif")
