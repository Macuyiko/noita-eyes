import json
from native import HERE,ROOT,IMAGE,CHECKER,sha,invoke,verified,save

def main():
    source=ROOT/'experiments/naugam_eyes_proof'
    audit=json.loads((source/'audit.json').read_bytes());assert audit['status']=='PASS'and not audit['proof_verified']
    for path,value in audit['hashes'].items():assert sha(ROOT/path)==value,path
    cnf=source/'inputs/actual.cnf';proof=source/'proofs/actual.drat'
    assert sha(cnf)==audit['source_cnf_sha256']and sha(proof)==audit['proof_sha256']
    pre=[]
    pre.append(invoke('tiny_forward',CHECKER,['/input/tiny_unsat.cnf','/proof/tiny_unsat.drat','-f','-t','10'],30,memory=24))
    assert verified('tiny_forward',pre[-1])
    pre.append(invoke('invalid_forward',CHECKER,['/input/tiny_sat.cnf','/proof/invalid.drat','-f','-t','10'],30,memory=24))
    assert not verified('invalid_forward',pre[-1])and pre[-1]['exitcode']!=0
    save('preflight.json',dict(status='PASS',cases=pre));print('FORWARD PREFLIGHT PASS',flush=True)
    actual=invoke('actual_forward',CHECKER,['/input/actual.cnf','/proof/actual.drat','-f','-t','600'],660,memory=24)
    assert sha(cnf)==audit['source_cnf_sha256']and sha(proof)==audit['proof_sha256']
    paths=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[cnf,proof,source/'audit.json',source/'TRANSLATION.md']
    save('result.json',dict(image=IMAGE,checker=actual,proof_verified=verified('actual_forward',actual),hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
    print('FORWARD TERMINAL VERIFIED',verified('actual_forward',actual),flush=True)

if __name__=='__main__':main()
