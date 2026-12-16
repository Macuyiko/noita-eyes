import hashlib,json,subprocess,tempfile
from pathlib import Path
from unittest.mock import patch
from concurrent.futures import ProcessPoolExecutor
from pysat.formula import CNF
from pysat.solvers import Solver
from reflection_sync import ROOT,check
def certify(args):
    stride,rs,physical=args
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp);cnf=base/'formula.cnf';cert=base/'proof.drat'
        class Capture:
            def __init__(self,name,bootstrap_with):
                CNF(from_clauses=bootstrap_with).to_file(str(cnf))
                self.s=Solver(name='glucose4',bootstrap_with=bootstrap_with,with_proof=True)
            def __enter__(self):return self.s
            def __exit__(self,*args):
                if self.s.get_status() is False:cert.write_text('\n'.join(self.s.get_proof())+'\n',encoding='ascii')
                self.s.delete()
        with patch('reflection_sync.Solver',Capture):
            r=check(rs,stride,[(0,1,23),(6,7,19)],32,150000,physical=physical)
        if r['status'] is not False:return stride,{'verified':False,'status':r['status']}
        out=subprocess.run([str(Path(tempfile.gettempdir())/'eyes1465-drat.exe'),str(cnf),str(cert)],capture_output=True,check=True)
        assert b's VERIFIED' in out.stdout
        return stride,{'verified':True,'physical':physical,'cnfSHA256':hashlib.sha256(cnf.read_bytes()).hexdigest(),'proofSHA256':hashlib.sha256(cert.read_bytes()).hexdigest()}
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rs=[r[1:] for r in list(json.loads(raw)['full'].values())[:8]]
    prior=json.loads((ROOT/'experiments/reflection_sync_standalone.json').read_bytes())
    with ProcessPoolExecutor(max_workers=8) as ex:
        certs=dict(ex.map(certify,[(int(s),rs,s in prior['physical']) for s in prior['local']]))
    print(len(certs),sum(r['verified'] for r in certs.values()),flush=True)
    (ROOT/'experiments/reflection_sync_proofs.json').write_text(json.dumps({'corpusSHA256':hashlib.sha256(raw).hexdigest(),'certificates':certs}))
