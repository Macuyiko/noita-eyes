import hashlib
import importlib.util
import json
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; MODEL_ROOT=ROOT/'experiments/naugam_explicit_and'
spec=importlib.util.spec_from_file_location('frozen_N853_audit',MODEL_ROOT/'model.py')
M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def heads(rows,key):
    result=[]
    for row in rows:
        deck=key[:]; word=[]
        for c in row:
            h=deck.index(c); assert h<41; word.append(h); j=(h+33)%83
            deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]
        result.append(word)
    return result

def main():
    begin=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes())
    for name,value in result['hashes'].items():assert sha(ROOT/name)==value,name
    previous=json.loads((MODEL_ROOT/'audit.json').read_bytes()); assert previous['status']=='PASS'
    assert all(c['exact_key'] and c['reserve']==87 for c in previous['cases'])
    sources=json.loads((HERE/'controls.json').read_bytes()); assert sha(HERE/'controls.json')==sha(ROOT/'experiments/naugam_binary_flow83/controls.json')
    oldaudit=json.loads((ROOT/'experiments/naugam_binary_flow83/audit.json').read_bytes())
    param=result['parameter']; reports=[]
    for i,source in enumerate(sources):
        assert M.oracle.replay(source['inputs'],source['key'],param)==source['rows']
        assert source['train']==[r[:n] for r,n in zip(source['rows'],source['cuts'])]
        assert sum(map(len,source['train']))==817 and sum(len(r)-n for r,n in zip(source['rows'],source['cuts']))==210
        assert source['train_labels']==83==len({c for r in source['train'] for c in r})
        prior=oldaudit['source_reports'][i]; assert digest(source['key'])==prior['source_key_sha256'] and digest(source['train'])==prior['training_sha256']
    probe=json.loads((HERE/'launch_probe.json').read_bytes()); assert probe['popen_pid']==probe['child']['pid']
    for rec in result['outcomes']:
        case=rec['case']; source=sources[case]; request=json.loads((HERE/f'case{case}_request.json').read_bytes())
        assert set(request)=={'case','rows','parameter'} and request['rows']==source['train'] and request['parameter']==param
        truth=np.load(HERE/f'case{case}_truth.npz')['primal'].astype(float)
        assert M.oracle.check_primal(source['train'],param,truth)==0 and M.check_products(source['train'],param,truth)==0
        modelpath=HERE/f'case{case}_model.json'
        if modelpath.exists():
            meta=json.loads(modelpath.read_bytes()); nodes,_=M.dense.graph(source['train']); xcount=len(nodes)*83*83
            assert meta['variables']==len(truth) and meta['and_rows']==2*(len(truth)-xcount)
            assert (HERE/f'case{case}_known_check.json').stat().st_mtime<modelpath.stat().st_mtime
        samples=[json.loads(s) for s in (HERE/f'case{case}_resources.jsonl').read_text().splitlines()]
        assert len(samples)==rec['resource_samples'] and all(r['pid']==rec['native_pid'] for r in samples)
        report=dict(case=case,known_flow_and_product_residual=0,actual_interpreter_monitored_from_start=True,
                    sampled_peak_rss=max(r['peak_rss'] for r in samples),observed_peak_private=max(r['private'] for r in samples),
                    minimum_available=min(r['available'] for r in samples),external_stop=rec['external_stop'])
        native=rec.get('native',{}); key=native.get('key')
        if key is not None:
            value=np.load(HERE/f'case{case}_primal.npz')['primal']; M.oracle.check_primal(source['train'],param,value); M.check_products(source['train'],param,value)
            assert np.minimum(abs(value),abs(value-1)).max()<1e-6 and M.oracle.valid(source['train'],key,param)
            predicted=M.oracle.replay(source['inputs'],key,param)
            reserve=sum(a==b for r,s,n in zip(predicted,source['rows'],source['cuts']) for a,b in zip(r[n:],s[n:]))
            equal=heads(source['train'],key)==[word[:n] for word,n in zip(source['inputs'],source['cuts'])]
            assert reserve==rec['reserve_matches'] and equal==rec['training_heads_equal'] and rec['exact_key']==(key==source['key'])
            report.update(key_returned=True,exact_key=rec['exact_key'],reserve=reserve,training_heads_equal=equal)
        else:
            assert rec['reserve_matches'] is None and not rec['exact_key']; report['key_returned']=False
        reports.append(report)
    paths=[HERE/'check.py',HERE/'result.json',MODEL_ROOT/'model.py',MODEL_ROOT/'audit.json',ROOT/'experiments/naugam_swap_flow/check.py']
    audit=dict(status='PASS',cases=reports,source_validation='Copied immutable N850 sources replay and original key/train hashes checked; no source regenerated/selected.',
               scope='Full base flow/product vectors checked; generic sparse-row proof and exact base/AND audit reused from N853, not full83 sparse-matrix reconstruction.',
               seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):sha(p) for p in paths})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__':main()
