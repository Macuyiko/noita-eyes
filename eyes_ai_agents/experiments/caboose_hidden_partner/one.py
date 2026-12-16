import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.caboose_hidden_partner.run import solve,COPIES

files = ["data/corpus.json","experiments/caboose_hidden_partner/result.json",
         "experiments/caboose_hidden_partner/ONE_PLAN.md","experiments/caboose_hidden_partner/one.py",
         "experiments/caboose_hidden_partner/run.py"]
rows = json.loads((ROOT/files[0]).read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
results = []
for k,same,legacy in itertools.product((11,12),(False,True),(False,True)):
    seqs = [rows[n][t:t+24+2*(n=="W1")] for n,t in COPIES]
    base = list(range(24))
    w = base[:k]+[24,25]+base[k:]
    patterns = [base,base,w,w]
    equal = {"head":([(24,25)] if same else [])+([(24,11)] if legacy and k==11 else []),
             "hub":[(0,i) for i in range(1,26)]}
    different = {"head":[] if same else [(24,25)],"hub":[]}
    r = solve(seqs,patterns,equal,different)
    print(k,same,legacy,r["status"],flush=True)
    results.append(dict(boundary=k,same=same,legacy=legacy,**r))
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"one.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
