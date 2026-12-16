import hashlib,json,subprocess,tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from pysat.formula import CNF
from pysat.solvers import Solver
from reflection_sync import ROOT,check
from reflection_sync_backward import encode
TIES=[(0,1,24),(6,7,20)]
def proof(args):
    s,rs,mode,d=args
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp);cnf=base/'formula.cnf';cert=base/'proof.drat'
        def solve(cs):
            CNF(from_clauses=cs).to_file(str(cnf))
            with Solver(name='glucose4',bootstrap_with=cs,with_proof=True) as sol:
                sol.conf_budget(180000);status=sol.solve_limited()
                if status is False:cert.write_text('\n'.join(sol.get_proof())+'\n',encoding='ascii')
                return status
        if mode=='local':
            class Captured(Exception):pass
            snapshot={}
            def capture(name,bootstrap_with):snapshot['cs']=bootstrap_with;raise Captured
            with patch('reflection_sync.Solver',capture):
                try:check(rs,s,TIES,d,1)
                except Captured:pass
            status=solve(snapshot['cs'])
        else:
            cs,_,_=encode(rs,s,TIES,d);status=solve(cs)
        if status is not False:return s,{'status':status,'verified':False}
        v=subprocess.run([str(Path(tempfile.gettempdir())/'eyes1465-drat.exe'),str(cnf),str(cert)],capture_output=True,check=True)
        assert b's VERIFIED' in v.stdout
        return s,{'status':False,'verified':True,'mode':mode,'depth':d,'cnfSHA256':hashlib.sha256(cnf.read_bytes()).hexdigest(),'proofSHA256':hashlib.sha256(cert.read_bytes()).hexdigest(),'lines':len(cert.read_bytes().splitlines())}

if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rs=list(json.loads(raw)['full'].values())[:8]
    out={'frame':'raw0 first eight','corpusSHA256':hashlib.sha256(raw).hexdigest(),'encoderSHA256':hashlib.sha256((ROOT/'experiments/reflection_sync_backward.py').read_bytes()).hexdigest(),'ties':TIES,'distance':[s for s in range(83) if min(s,83-s)>20],'proofs':{}}
    live=sorted(set(range(83))-set(out['distance']))
    for mode,d in [('local',32),('physical',40)]:
        with ProcessPoolExecutor(max_workers=6) as ex:
            results=dict(ex.map(proof,[(s,rs,mode,d) for s in live]))
        out['proofs'].update({s:v for s,v in results.items() if v['verified']})
        live=[s for s in live if not results[s]['verified']]
        print(mode,len(out['proofs']),live,flush=True)
        (ROOT/'experiments/reflection_sync_raw0_proofs.json').write_text(json.dumps(out))
