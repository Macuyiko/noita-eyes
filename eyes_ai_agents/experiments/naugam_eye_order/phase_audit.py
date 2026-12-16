"""Verify the independent-phase cutoff with direct circular span checks."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from audit import HERE, ROOT, ordered, fit


@njit
def count(rows):
    total=0
    for c in range(6):
        for i in range(24):
            for j in range(120):
                for k in range(120):
                    key=ordered(c,i,j,k,False)
                    for n in range(len(rows)):
                        if not fit(rows[n:n+1],key,33,8,41):
                            break
                    else:
                        total+=1
    return total


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior=HERE/"phase_result.json"
    output=json.loads(prior.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in output["hashes"].items())
    depth=output["results"]["actual"]["depth"]
    assert depth<16
    value=count(np.array([a[1:depth+2] for a in rows.values()]))
    assert not value
    print("independent-phase exact cutoff",depth,value)
    paths=(source,prior,HERE/"audit.py",Path(__file__))
    payload=dict(depth=depth,next_depth_survivors=value,
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"phase_audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
