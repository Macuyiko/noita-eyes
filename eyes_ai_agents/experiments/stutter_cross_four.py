import hashlib,json
from pathlib import Path
from stutter_cross_sparse import check,run,data,old,src,prior
here=Path(__file__).parent
path=here/"stutter_cross_cut.json"
sparse=json.loads(path.read_bytes())["sparse"][1]
idx=old["repeat_positions"]["indices"];sel=sparse["indices"]
seen=0;found=None
for raw,d in sparse["survivors"]:
    for rec in run(data,raw,d,idx,22,True,False,sel):
        for bits in rec["passing"]:
            res=check(data,raw,d,idx,sel,bits)
            seen+=1
            if res["feasible"]:
                found=dict(raw=raw,delta=d,bits=bits,**res)
                break
        if found:break
    if found:break
print("four anchors",seen,None if not found else (found["raw"],found["delta"],found["bits"]),flush=True)
files=(Path(__file__),here/"stutter_cross_sparse.py",here/"stutter_cross_cut.py",here/"stutter_weak_phase.py",src,prior,path)
Path(__file__).with_suffix(".json").write_text(json.dumps(dict(trials=seen,first_witness=found,indices=sel,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
