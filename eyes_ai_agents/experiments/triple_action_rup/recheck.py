"""Clean sequential replay of all saved certificates, without a SAT backend."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import checker

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREVIOUS=ROOT/'experiments/triple_action_cnf'
sys.path.insert(0,str(PREVIOUS))
spec=importlib.util.spec_from_file_location('certificate_cnf',PREVIOUS/'proof_audit.py')
cnf=importlib.util.module_from_spec(spec);spec.loader.exec_module(cnf)


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    prior=json.loads((PREVIOUS/'result.json').read_text()); phase=prior['phases'][0]
    maps=[{int(k):v for k,v in m.items()} for m in phase['maps']]; checks=[]; started=time.monotonic()
    for i in range(9):
        begin=time.monotonic(); record=phase['terminal'][str(i)]; prefix=f'actual_{i:03}'
        raw=gzip.open(PREVIOUS/f'{prefix}.cnf.gz','rb').read();assert hashlib.sha256(raw).hexdigest()==record['cnf_sha256']
        n,clauses=cnf.parse(raw); n2,expected,_=cnf.regenerate(9,maps,record['last']);assert n==n2 and clauses==expected
        path=PREVIOUS/f'{prefix}.drup.gz'; assert sha(path)==record['proof_sha256']
        proof=gzip.open(path,'rt',encoding='ascii').read().splitlines(); assert len(proof)==record['proof_lines'] and len(proof)<=500000
        out=checker.verify(n,clauses,proof); elapsed=time.monotonic()-begin
        assert out['status']=='CHECKED_RUP_UNSAT' and elapsed<300
        checks.append({'index':i,'verification':out,'seconds':elapsed,'cnf_sha256':record['cnf_sha256'],'proof_sha256':record['proof_sha256']})
        print(i,'CHECKED_RUP_UNSAT',round(elapsed,3),flush=True)
    out={'status':'ALL_NINE_CHECKED','cases':checks,'seconds':time.monotonic()-started,'checker_sha256':sha(HERE/'checker.py'),
         'recheck_sha256':sha(Path(__file__)),'source_result_sha256':sha(PREVIOUS/'result.json')}
    (HERE/'recheck.json').write_text(json.dumps(out,indent=2)+'\n'); print('Clean sequential verification complete',flush=True)


if __name__=='__main__':main()
