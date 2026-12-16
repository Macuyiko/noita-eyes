import hashlib
import json
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
r=json.loads((here/"result.json").read_bytes())
for path,h in r["hashes"].items():
    assert hashlib.sha256((root/path).read_bytes()).hexdigest()==h
rows=json.loads((root/"data/corpus.json").read_bytes())["full"]
forced=json.loads((root/"experiments/release_head_words/hidden.json").read_bytes())["results"]
assert rows["E1"][1:4]==[66,5,48] and rows["W2"][1:4]==[66,5,49]
for name,c in r["results"].items():
    assert 48 in forced[name]["hidden"]
    assert set(c["free"])|{66}==set(range(83))-set(forced[name]["hidden"])
    for i,result in enumerate(c["cases"]):
        enabled={v for j,v in enumerate(c["free"]) if i>>j&1}
        if {5,49}.isdisjoint(enabled):
            assert result==["distinct",[["E1",3],["W2",3]],1]
        else:
            assert result[0]=="open"
    assert len(c["cases"])==8192
print("PASS early-branch certificate for all 6144 exclusions across three policies")
