import concurrent.futures,json,multiprocessing,subprocess
from core import HERE,ROOT,sha,digest,propagate
from preflight import decode
def main():
    assert not(HERE/'result.json').exists();pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    rawpath=ROOT/'data/corpus.json';raw=json.loads(rawpath.read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    srcpath=ROOT/'experiments/naugam_nonce_resync_s8/source.json';src=json.loads(srcpath.read_bytes());param=[83,33,8,41];assert src['parameter']==param and src['seed']==899000
    assert decode(src['rows'],src['key'],param)==src['words'] and sum(map(len,src['rows']))==1036
    assert src['words'][6][2]!=src['words'][7][2]and src['words'][6][3]==src['words'][7][3]
    files=list(HERE.glob('*.py'))+[HERE/'PLAN.md',HERE/'preflight.json',rawpath,srcpath]
    frozen={str(p.relative_to(ROOT)):sha(p)for p in files}
    manifest=dict(parameter=param,workers=16,max_sweeps=64,seconds_per_case=600,source_sha256=sha(srcpath),key_sha256=digest(src['key']),words_sha256=digest(src['words']),
                  no_truth_in_worker_requests=True,all_initial_domains_unrestricted=True,all_target_exposed=True,coordinates='zero-based/header-inclusive/half-open',hashes=frozen)
    (HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');frozen[str((HERE/'manifest.json').relative_to(ROOT))]=sha(HERE/'manifest.json')
    with concurrent.futures.ProcessPoolExecutor(max_workers=16,mp_context=multiprocessing.get_context('spawn'))as pool:
        print('SOURCE CONTROL',flush=True);control=propagate(src['rows'],param,pool,truth=(src['key'],src['words']))
        assert control['status']!='IMPOSSIBLE_RELAXATION'
        (HERE/'control.json').write_text(json.dumps(control,indent=2)+'\n');print('CONTROL TERMINAL',control['status'],flush=True)
        print('ACTUAL NO WORD GUESSES',flush=True);target=propagate(actual,param,pool)
        (HERE/'actual.json').write_text(json.dumps(target,indent=2)+'\n');print('ACTUAL TERMINAL',target['status'],flush=True)
    result=dict(status='TERMINAL',parameter=param,control_status=control['status'],actual_status=target['status'],workers=16,
                control_sweeps=len(control['history']),actual_sweeps=len(target['history']),control_sha256=sha(HERE/'control.json'),actual_sha256=sha(HERE/'actual.json'),hashes=frozen,
                no_full_key_or_plaintext_claim=True)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
