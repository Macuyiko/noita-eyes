import hashlib,json
import numpy as np
from pathlib import Path
from seven_rotation_closure import R,A,O,ids,ix,sites,edge,eq,weak,close,src,prior,wins,rows
here=Path(__file__).parent
site=("E4",96)
extra=(1,28)
def mask_test(value):
    r=R.copy();a=A.copy()
    for m in (r,a):
        m[ids[site],rows["E4"][96]]-=1;m[ids[site],value]+=1
    pairs=[tuple(map(ids.get,edge(i,j))) for i,j in sorted(weak|{extra})]
    equations=np.array([v[l]-v[k] for l,k in pairs for v in (r,a)])
    _,collision=close(equations,r,a,O)
    return collision
if __name__=="__main__":
    tested=[mask_test(c) for c in range(83)]
    print("open",[c for c,r in enumerate(tested) if r is None])
    # Hand certificate. A transfer stays constant at the following read when
    # the current inputs agree. In a ring, a repeated card pair identifies
    # the same displacement even across an unassumed stretch.
    for p,t,q,s,indices,expected in [
        ("E2",39,"E2",74,[7,8,16,17,18],[(13,72),(64,57),(13,72),(16,42),(10,5)]),
        ("W1",30,"E2",35,[0,1,14,15],[(21,40),(19,49),(19,49),(48,64)]),
        ("W1",34,"W1",64,[7,8,16,17],[(44,46),(48,17),(44,46),(26,67)])]:
        assert [(rows[p][t+i],rows[q][s+i]) for i in indices]==expected
    assert [(rows["E4"][68+j],rows["W4"][71+j]) for j in (26,27,29)]==[(26,21),(57,5),(40,67)]
    assert rows["W4"][99]==17
    files=(Path(__file__),here/"seven_rotation_closure.py",here/"repeat_rotation_closure.py",src,prior)
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(cell=site,observed=rows["E4"][96],collisions=tested,scope="Masked only in the ring equations; weak anchors kept from the previously exposed corpus. Conditional reconstruction, not blind evidence of plaintext.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
