"""Post-evaluation completion of explicitly corrupted-reading negative fixtures.

The producer's preflight damaged the supplied plaintext, not the reading arrays.
This completes that planned distinction without changing or rerunning large fits.
"""
import hashlib,json
from pathlib import Path
from run import order_search,physical
P=Path(__file__).resolve().parent;sha=lambda b:hashlib.sha256(b).hexdigest()
checks=[]
for n in (3,4,5):
    C=list(reversed(range(n)))
    for constant in (False,True):
        F=[0 if constant else i%2 for i in range(n)]
        U=[F[C.index(c)] for c in range(n)];L=[F[C.index(c)-1] for c in range(n)]
        rows=[list(range(n))+[0,1]];plain=physical(rows,C,U)
        badU=list(U);badL=list(L);badU[1]=badL[1]=99
        got=order_search(rows,plain,badU,badL)
        assert got['status']=='UNSAT_READING'
        checks.append(dict(n=n,constant=constant,status=got['status']))
out=dict(timing='AFTER eight calibration cases; no fitter/result/selection change',producer_sha256=sha((P/'run.py').read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),checks=checks)
(P/'postcheck_controls.json').write_text(json.dumps(out,indent=2)+'\n');print('Six corrupted-reading negatives pass; post-evaluation timing recorded')
