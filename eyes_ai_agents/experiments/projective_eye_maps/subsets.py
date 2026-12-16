import hashlib
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root))
from experiments.projective_eye_maps.run import words

files=["experiments/projective_eye_maps/result.json","experiments/projective_eye_maps/run.py",
       "experiments/projective_eye_maps/SUBSET_PLAN.md","experiments/projective_eye_maps/subsets.py"]
r=json.loads((root/files[0]).read_bytes())
maps=[dict(m) for m in r["results"]["registered"]["maps"]]
cases=[]
for mask in range(1,16):
    ids=[i for i in range(4) if mask>>i&1]
    result=words([maps[i] for i in ids])
    cases.append(dict(ids=ids,**result))
print([(c["ids"],c["witness"] is not None) for c in cases])
hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"subsets.json").write_text(json.dumps(dict(hashes=hashes,cases=cases),indent=2)+"\n")
