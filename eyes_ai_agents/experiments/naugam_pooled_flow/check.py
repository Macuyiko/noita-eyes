import hashlib
import itertools as it
import json
import random
import time
from pathlib import Path
import numpy as np
from oracle import indices,check_values

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def literal(rows,key,param):
    p,d,s,k=param
    for row in rows:
        deck=list(key)
        for c in row:
            h=deck.index(c)
            if h>=k:return False
            j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s] if s else deck
    return True

def encrypt(words,key,param):
    p,d,s,k=param; result=[]
    for word in words:
        deck=list(key); row=[]
        for h in word:
            row.append(deck[h]); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s] if s else deck
        result.append(row)
    return result

def main():
    begin=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes()); pre=json.loads((HERE/'preflight.json').read_bytes())
    for name,digest in result['hashes'].items(): assert sha(ROOT/name)==digest
    for name,digest in pre['hashes'].items(): assert sha(HERE/name)==digest
    checked=bound=0
    for case,summary in zip(pre['cases'],pre['summaries']):
        p,d,s,k=case['parameter']; roots=[]; first={row[0] for row in case['rows'] if row}
        for key in it.permutations(range(p)):
            checked+=1
            if any(key.index(c)>=k for c in first):bound+=1
            if literal(case['rows'],key,case['parameter']): roots.append(list(key))
        assert roots==summary['valid_keys']
    assert checked==pre['root_checks']==5280 and bound==pre['bound_rejections'] and checked-bound==pre['calls']
    tiny=np.load(HERE/'tiny_truth.npz')
    for name in tiny.files:check_values(pre['cases'][int(name)]['rows'],pre['cases'][int(name)]['parameter'],tiny[name])
    sources=json.loads((HERE/'controls.json').read_bytes()); assert sha(HERE/'controls.json')==sha(ROOT/'experiments/naugam_flow29/controls.json')
    param=result['parameter']
    for i,source in enumerate(sources):
        rng=random.Random(848000+i); key=rng.sample(range(29),29); words=[[rng.randrange(14) for _ in range(116)] for _ in range(3)]
        assert key==source['key'] and words==source['words'] and encrypt(words,key,param)==source['full']
    probe=json.loads((HERE/'launch_probe.json').read_bytes())
    assert probe['popen_pid']==probe['child']['pid'] and probe['resources']['rss']>10*2**20
    reports=[]
    for rec in result['outcomes']:
        i=rec['case']; source=sources[i]; request=json.loads((HERE/f'case{i}_request.json').read_bytes())
        assert set(request)=={'case','rows','parameter'} and request['rows']==source['train'] and request['parameter']==param
        truth=np.load(HERE/f'case{i}_truth.npz')['primal']; error=check_values(source['train'],param,truth)
        known=json.loads((HERE/f'case{i}_known_check.json').read_bytes()); assert known['residual']==error==0 and known['checked_before_unknown_fit']
        assert (HERE/f'case{i}_known_check.json').stat().st_mtime<(HERE/f'case{i}_model.json').stat().st_mtime
        _,_,future,_,_,n=indices(source['train'],param); meta=json.loads((HERE/f'case{i}_model.json').read_bytes())
        assert meta['variables']==meta['binary']==n==len(truth) and meta['live_counts']==list(map(len,future))
        samples=[json.loads(line) for line in (HERE/f'case{i}_resources.jsonl').read_text().splitlines()]
        assert len(samples)==rec['resource_samples'] and all(r['pid']==rec['native_pid'] for r in samples)
        assert max(r['peak_rss'] for r in samples)>10*2**20
        log=(HERE/f'case{i}.log').read_text(); assert 'Running HiGHS 1.8.0' in log and 'only True or False is allowed' not in log
        report=dict(case=i,known_truth_residual=error,variables=n,actual_interpreter_monitored=True,
                    native_seconds=rec.get('native',{}).get('native_seconds'),external_stop=rec['external_stop'])
        key=rec.get('native',{}).get('key')
        if key is not None:
            value=np.load(HERE/f'case{i}_primal.npz')['primal']; check_values(source['train'],param,value)
            assert np.minimum(abs(value),abs(value-1)).max()<1e-6 and literal(source['train'],key,param)
            pred=encrypt(source['words'],key,param); reserved=sum(a==b for r,s in zip(pred,source['full']) for a,b in zip(r[87:],s[87:]))
            assert reserved==rec['reserve_matches'] and rec['exact_key']==(key==source['key'])
            report.update(key_returned=True,reserve=reserved)
        else:
            assert rec['reserve_matches'] is None and not rec['exact_key']; report['key_returned']=False
        reports.append(report)
    paths=[HERE/'check.py',HERE/'result.json',HERE/'preflight_initial.py',HERE/'preflight_initial_failure.json',
           HERE/'runtime_initial.py',HERE/'launch_probe_initial_failure.json',HERE/'tiny_truth.npz']
    audit=dict(status='PASS',cases=reports,root_keys_independently_enumerated=checked,bound_contradictions=bound,
               full_fixed_root_LP_calls=pre['calls'],seconds=time.monotonic()-begin,
               setup_corrections=['Root test pins now intersect read bounds; initial failing harness retained.',
                                  'Direct-base launch explicitly transfers resolved sys.path after isolated base ignored PYTHONPATH; successful pre-fit PID probe retained.'],
               hashes={str(p.relative_to(ROOT)):sha(p) for p in paths})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__':main()
