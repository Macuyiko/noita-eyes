"""Verify unrestricted-prefix exclusions and close the remaining rate at raw32."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from wheel_phase_cnf import solver,target,corpus

def verify(b):
    return b,solver([r[:32] for r in target],83,b,300000,b==1,True)

if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        result=dict(pool.map(verify,[1,37,38,39,40,41]))
    print([(b,r["result"],bool(r["certificate"])) for b,r in result.items()])
    result["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__),Path(__file__).with_name("wheel_phase_cnf.py"))}
    Path(__file__).with_suffix(".json").write_text(json.dumps(result))
