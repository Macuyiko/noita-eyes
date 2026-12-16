import hashlib
import json
from itertools import combinations
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
key=here/"faro_mirrors/joint_key.json"
rows=json.loads(src.read_bytes())["full"]
arch=json.loads(key.read_bytes())["witness"]
shape=here/"joint_key_shape.json"
strong=here/"joint_key_free_reserve.json"
files=[json.loads(p.read_bytes()) for p in (shape,strong)]
# Independent update of card->head, without moving or indexing a deck list.
def inputs(deck,line):
    pos={x:h for h,x in enumerate(deck)}
    text=[]
    for c in line[1:]:
        h=pos[c];text.append(h)
        swap=h in arch["special"]
        pos={x:((2 if s==0 else 0 if s==2 else s)-1)%83 if swap else (s-1)%83 for x,s in pos.items()}
    return text
witnesses=[arch["initial"]]+[d["deck"] for data in files for d in data["roots"].values()]
choices=[{} for _ in range(42)]
for deck in witnesses:
    assert sorted(deck)==list(range(83))
    out={n:inputs(deck,row) for n,row in rows.items()}
    assert sum(a!=b for a,b in zip(out["E1"][:49],out["W1"][:49]))==4
    assert sum(out[n][i]!=out[m][i] for n,m in combinations(("E1","W1","E2"),2) for i in range(24,28))==8
    for i in range(42):
        choices[i][str(out["E4"][i]==out["E5"][i])]=hashlib.sha256(bytes(deck)).hexdigest()
amb=[i+1 for i,c in enumerate(choices) if len(c)==2]
assert amb==list(range(22,43))
assert all(rows["E4"][i]==rows["E5"][i] for i in range(1,21)) and rows["E4"][21]!=rows["E5"][21]
print(amb)
(here/"joint_key_shape_audit.json").write_text(json.dumps(dict(choices=choices,combined_sources=[str(p.name) for p in (shape,strong)],hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (shape,strong,src,key,Path(__file__))}),indent=2))
