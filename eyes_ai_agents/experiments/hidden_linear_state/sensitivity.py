"""Third-order sensitivity to removing both overlaps and entry ties."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from audit import audit3, equations, source
from order3 import HERE,ROOT,P,old,relations,scan


def main():
    src=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    full=json.loads(src.read_bytes())["full"]
    assert sum(map(len,full.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    keep=[(a,i+1,b,j+1,n-1) for index,(a,i,b,j,n) in enumerate(windows) if index in (0,3)]
    def ties(gap):
        return old.groups(keep,None,True)+old.groups([],gap,False)[1:]
    left=relations(full,ties(11))
    right=relations(full,ties(12))
    eq=np.array(sorted(left&right,key=lambda r:(len(set(r)),r)),np.int64)
    verify_l,_=equations(full,source.policies(keep,None,True)+source.policies([],11,False)[1:],3)
    verify_r,_=equations(full,source.policies(keep,None,True)+source.policies([],12,False)[1:],3)
    assert verify_l&verify_r==left&right
    proof,early,passed=scan(eq)
    checked,a,b,c=audit3(eq,proof)
    assert a==-1 and checked==P**3-len(passed)
    path=HERE/"sensitivity_proof.npy"
    np.save(path,proof,allow_pickle=False)
    print("trimmed/no overlaps",len(eq),early,len(passed),passed[:10],checked,flush=True)
    files=(src,coords,HERE/"SENSITIVITY_PLAN.md",HERE/"order3.py",HERE/"audit.py",Path(__file__),path)
    payload=dict(eq=eq.tolist(),early=early,survivors=passed,checked=checked,
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in files})
    (HERE/"sensitivity_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
