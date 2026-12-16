import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/naugam_swap_flow'))
from check import check_primal,replay

def main():
    started=time.monotonic(); sources=json.loads((HERE/'controls.json').read_bytes()); source=sources[0]
    request=json.loads((HERE/'case0_request.json').read_bytes()); assert request['rows']==source['train']
    assert replay(source['inputs'],source['key'],[83,33,8,41])==source['rows']
    value=np.load(HERE/'case0_truth.npz')['primal'].astype(float)
    residual=check_primal(source['train'],[83,33,8,41],value)
    result=dict(status='PASS',case=0,full_primal_variables=len(value),residual=residual,
                train_labels=source['train_labels'],train_heads=source['train_heads'],seconds=time.monotonic()-started,
                timing='Independent full-vector check after native fitting began; known source vector never delivered to worker.')
    (HERE/'known0_audit.json').write_text(json.dumps(result,indent=2)+'\n'); print(result,flush=True)

if __name__=='__main__': main()
