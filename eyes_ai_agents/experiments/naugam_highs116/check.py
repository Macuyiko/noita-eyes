import itertools as it
import json
import random
import time
from pathlib import Path
import numpy as np
from scipy.sparse import vstack
from adapter import HERE,ROOT,dense,oracle,fingerprint,sha

def main():
    started=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes()); pre=json.loads((HERE/'preflight.json').read_bytes())
    for report in [result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    small=json.loads((ROOT/'experiments/naugam_swap_flow/controls.json').read_bytes()); archive=np.load(HERE/'preflight_primal.npz')
    for source in small:
        for rows,expected in [(source['train'],[source['key']]),(source['negative'],[])]:
            assert [list(k) for k in it.permutations(range(7)) if oracle.valid(rows,k,(7,3,1,3))]==expected
    for rec in pre['cases']:
        meta=rec['metadata']; assert meta['version']=='1.16.0' and meta['canonical_input_sha256']==meta['native_roundtrip_sha256']
        assert sha(Path(meta['highspy_binary_path']))==meta['highspy_binary_sha256']
        if rec['name'].startswith('positive'):
            i=int(rec['name'][-1]); value=archive[rec['name']]; oracle.check_primal(small[i]['train'],(7,3,1,3),value)
            assert rec['key']==small[i]['key']
    sources=json.loads((HERE/'controls.json').read_bytes()); assert sha(HERE/'controls.json')==sha(ROOT/'experiments/naugam_flow29/controls.json')
    probe=json.loads((HERE/'launch_probe.json').read_bytes()); assert probe['popen_pid']==probe['child']['pid']
    reports=[]; param=result['parameter']
    for i,source in enumerate(sources):
        rng=random.Random(848000+i); key=rng.sample(range(29),29); words=[[rng.randrange(14) for _ in range(116)] for _ in range(3)]
        assert key==source['key'] and words==source['words'] and oracle.replay(words,key,param)==source['full']
    for rec in result['outcomes']:
        i=rec['case']; source=sources[i]; request=json.loads((HERE/f'case{i}_request.json').read_bytes())
        assert set(request)=={'case','rows','parameter'} and request['rows']==source['train'] and request['parameter']==param
        meta=json.loads((HERE/f'case{i}_model.json').read_bytes())['metadata']; mod=dense.model(source['train'],param)
        matrix=vstack([mod['eq'],mod['ub']],format='csc')
        expected=fingerprint(matrix,np.zeros(mod['variables']),mod['bounds'][:,0],mod['bounds'][:,1],
                             np.r_[mod['b'],np.full(len(mod['bub']),-np.inf)],np.r_[mod['b'],mod['bub']],np.ones(mod['variables'],dtype=np.uint8))
        assert expected==meta['canonical_input_sha256']==meta['native_roundtrip_sha256']
        assert meta['version']=='1.16.0' and meta['options']==dict(time_limit=120.0,threads=16,parallel='on',presolve='on')
        assert sha(Path(meta['highspy_binary_path']))==meta['highspy_binary_sha256']
        assert all(r['metadata']['highspy_binary_sha256']==meta['highspy_binary_sha256'] for r in pre['cases'])
        truth=np.load(HERE/f'case{i}_truth.npz')['primal']; assert oracle.check_primal(source['train'],param,truth)==0
        assert (HERE/f'case{i}_known_check.json').stat().st_mtime<(HERE/f'case{i}_model.json').stat().st_mtime
        samples=[json.loads(s) for s in (HERE/f'case{i}_resources.jsonl').read_text().splitlines()]
        assert len(samples)==rec['resource_samples'] and all(s['pid']==rec['native_pid'] for s in samples)
        log=(HERE/f'case{i}.log').read_text(); assert 'Running HiGHS 1.16.0' in log
        report=dict(case=i,native_model_matches_frozen_equations=True,binary_sha256=meta['highspy_binary_sha256'],
                    model_sha256=expected,known_truth_residual=0,external_stop=rec['external_stop'])
        native=rec.get('native',{}); key=native.get('key')
        if key is not None:
            value=np.load(HERE/f'case{i}_primal.npz')['primal']; oracle.check_primal(source['train'],param,value)
            assert np.minimum(abs(value),abs(value-1)).max()<1e-6 and oracle.valid(source['train'],key,param)
            predicted=oracle.replay(source['words'],key,param)
            reserved=sum(a==b for r,s in zip(predicted,source['full']) for a,b in zip(r[87:],s[87:]))
            assert reserved==rec['reserve_matches'] and rec['exact_key']==(key==source['key'])
            report.update(key_returned=True,exact_key=rec['exact_key'],reserve=reserved)
        else:
            assert rec['reserve_matches'] is None and not rec['exact_key']; report['key_returned']=False
        reports.append(report)
    audit=dict(status='PASS',cases=reports,exhaustive_tiny_root_checks=20160,seconds=time.monotonic()-started,
               hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'check.py',HERE/'result.json',HERE/'preflight.json',
                ROOT/'experiments/naugam_swap_flow/check.py']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__': main()
