import itertools as it
import json
import random
import time
import numpy as np
from model import HERE,ROOT,dense,oracle,model,check_products,sha

def main():
    begin=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes()); pre=json.loads((HERE/'preflight.json').read_bytes())
    for report in [result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    for h,r,z,accepted in pre['truth_table']:assert accepted==(z==h*r)
    small=json.loads((ROOT/'experiments/naugam_swap_flow/controls.json').read_bytes()); values=np.load(HERE/'preflight_primal.npz')
    for i,source in enumerate(small):
        for negative in [False,True]:
            rows=source['negative'] if negative else source['train']; valid=[list(k) for k in it.permutations(range(7)) if oracle.valid(rows,k,(7,3,1,3))]
            assert valid==([] if negative else [source['key']])
            if not negative:
                oracle.check_primal(rows,(7,3,1,3),values[str(2*i)]); check_products(rows,(7,3,1,3),values[str(2*i)])
    sources=json.loads((HERE/'controls.json').read_bytes()); assert sha(HERE/'controls.json')==sha(ROOT/'experiments/naugam_flow29/controls.json')
    probe=json.loads((HERE/'launch_probe.json').read_bytes()); assert probe['popen_pid']==probe['child']['pid']
    reports=[]; param=result['parameter']; p,d,s,k=param
    for rec in result['outcomes']:
        i=rec['case']; source=sources[i]; rng=random.Random(848000+i); key=rng.sample(range(p),p); words=[[rng.randrange(k) for _ in range(116)] for _ in range(3)]
        assert key==source['key'] and words==source['words'] and oracle.replay(words,key,param)==source['full']
        request=json.loads((HERE/f'case{i}_request.json').read_bytes()); assert set(request)=={'case','rows','parameter'} and request['rows']==source['train']
        base=dense.model(source['train'],param); augmented=model(source['train'],param)
        assert base['variables']==augmented['variables'] and np.array_equal(base['bounds'],augmented['bounds'])
        assert (base['eq']!=augmented['eq']).nnz==0 and np.array_equal(base['b'],augmented['b'])
        offset=len(base['bub']); assert (base['ub']!=augmented['ub'][:offset]).nnz==0
        assert np.array_equal(base['bub'],augmented['bub'][:offset])
        added=augmented['ub'][offset:]; rhs=augmented['bub'][offset:]; row=0
        for e,(v,c,w) in enumerate(base['edges']):
            flow=np.arange(base['xcount']+e*(p-1)*k,base['xcount']+(e+1)*(p-1)*k).reshape(p-1,k)
            others=[a for a in range(p) if a!=c]
            for h in range(k):
                H=v*p*p+c*p+h
                for ai,a in enumerate(others):
                    Z=int(flow[ai,h]); R=v*p*p+a*p+(h+d)%p
                    for expected,bound in [({Z:1,H:-1},0),({H:1,R:1,Z:-1},1)]:
                        sl=slice(added.indptr[row],added.indptr[row+1]); got=dict(zip(map(int,added.indices[sl]),map(int,added.data[sl])))
                        assert got==expected and rhs[row]==bound; row+=1
        assert row==augmented['and_rows']==2*(base['variables']-base['xcount'])
        truth=np.load(HERE/f'case{i}_truth.npz')['primal']; assert oracle.check_primal(source['train'],param,truth)==0
        assert check_products(source['train'],param,truth)==0 and np.max(augmented['ub']@truth-augmented['bub'])<=0
        assert (HERE/f'case{i}_known_check.json').stat().st_mtime<(HERE/f'case{i}_model.json').stat().st_mtime
        samples=[json.loads(line) for line in (HERE/f'case{i}_resources.jsonl').read_text().splitlines()]
        assert len(samples)==rec['resource_samples'] and all(r['pid']==rec['native_pid'] for r in samples)
        key=rec['native']['key']; report=dict(case=i,base_unchanged=True,exact_added_rows=row,known_truth_residual=0)
        if key is not None:
            value=np.load(HERE/f'case{i}_primal.npz')['primal']; oracle.check_primal(source['train'],param,value); check_products(source['train'],param,value)
            assert np.minimum(abs(value),abs(value-1)).max()<1e-6 and oracle.valid(source['train'],key,param)
            forecast=oracle.replay(source['words'],key,param); reserve=sum(a==b for r,s in zip(forecast,source['full']) for a,b in zip(r[87:],s[87:]))
            assert rec['exact_key']==(key==source['key']) and reserve==rec['reserve_matches']
            report.update(exact_key=rec['exact_key'],reserve=reserve)
        reports.append(report)
    audit=dict(status='PASS',cases=reports,exhaustive_tiny_roots=20160,seconds=time.monotonic()-begin,
        hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'check.py',HERE/'result.json',HERE/'preflight.json',ROOT/'experiments/naugam_swap_flow/check.py']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__':main()
