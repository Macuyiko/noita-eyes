import collections,itertools,json,math,time
from fractions import Fraction
import numpy as np
from core import HERE,ROOT,call,loadlib,sha,decode,encrypt,check_suffix
from proofs import verify

def independent_decode(rows,key,param):
    p,d,s,k=param;words=[]
    for row in rows:
        loc={c:q for q,c in enumerate(key)};word=[];clock=0
        for c in row:
            x=loc[c];h=(x+clock)%p
            if h>=k:return None
            word.append(h);y=(x+d)%p;other=next(c0 for c0,q in loc.items()if q==y)
            loc[c]=y;loc[other]=x;clock=(clock+s)%p
        words.append(word)
    return words

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    for report in[result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    assert result['actual_fit']is False
    build=json.loads((HERE/'build.json').read_bytes())
    assert sha(HERE/'search.c')==build['source_sha256']and sha(HERE/'search.dll')==build['dll_sha256']
    old=json.loads((ROOT/'experiments/naugam_origin_dfs/preflight.json').read_bytes());lib=loadlib();total=0;tinyproofs=0;completions=0
    for i,case in enumerate(pre['cases']):
        rows=case['fixture']['rows'];param=case['fixture']['parameter'];p=param[0]
        allkeys=list(itertools.permutations(range(p)));total+=len(allkeys)
        expected=bytearray(independent_decode(rows,key,param)is not None for key in allkeys)
        assert sum(expected)==case['valid_keys']
        for learning in [False,True]:
            native=call(lib,rows,param,enumerate=True,learning=learning)
            assert native['status']in [0,1]and native['mask']==expected
            if not learning:assert native['nodes']==old['cases'][i]['modes'][-1]['nodes']
        suffix=HERE/f'tiny{i}_suffix.bin';check_suffix(suffix,rows,param)
        meta,reasons=verify(HERE/f'tiny{i}_proof.bin',rows,param,suffix);assert meta==case['proof'];tinyproofs+=meta['count']
        for reason in reasons:
            for key in allkeys:
                if all(key[q]==label for label,q in reason['bindings']):
                    completions+=1;assert independent_decode(rows,key,param)is None
    assert total==16230 and completions==pre['consistent_completions_checked']
    f=pre['cases'][0]['fixture'];parts=[call(lib,f['rows'],f['parameter'],enumerate=True,job=j,jobs=16)for j in range(16)]
    coverage=np.array([list(part['mask'])for part in parts],dtype=np.int32).sum(axis=0)
    assert np.all(coverage<=1)and int(coverage.sum())==pre['cases'][0]['valid_keys']
    small=json.loads((ROOT/'experiments/naugam_flow29/controls.json').read_bytes())[0]
    source=json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    for guided,tag,key,words in [(pre['guided_diagnostics'][0],'small',small['key'],[w[:87]for w in small['words']]),
                                (pre['guided_diagnostics'][1],'control',source['key'],source['inputs'])]:
        req=json.loads((HERE/(tag+'_request.json')).read_bytes());assert set(req)=={'rows','parameter','seconds','nodes','jobs'}
        assert independent_decode(req['rows'],key,req['parameter'])==words and encrypt(words,key,req['parameter'])==req['rows']
        assert guided['semantic_hint_used']and guided['not_unknown_recovery']and guided['outcome']['first_key']==key
        diag=call(lib,req['rows'],req['parameter'],guide=key);assert diag['status']==1 and diag['first_key']==key
        check_suffix(HERE/(tag+'_suffix.bin'),req['rows'],req['parameter'])
    assert len(result['outcomes'])==1 and result['outcomes'][0]['tag']=='small'
    outcome=result['outcomes'][0];worker=json.loads((HERE/'small_worker.json').read_bytes());req=json.loads((HERE/'small_request.json').read_bytes())
    assert not outcome['external_guard']and worker['status']==outcome['status']=='UNKNOWN'
    assert worker['first_key']is None and not outcome['strict_gate_pass']
    assert len(worker['jobs'])==16 and {r['job']for r in worker['jobs']}==set(range(16))
    hist=collections.Counter();proofs=[];kindcounts=[0,0]
    for job in worker['jobs']:
        assert job['nodes']<=req['nodes']+1 and job['status']in [0,2]and job['first_key']is None
        path=HERE/f"small_proof{job['job']}.bin";meta,reasons=verify(path,req['rows'],req['parameter'],HERE/'small_suffix.bin')
        assert meta['count']==job['learned'];kindcounts=[a+b for a,b in zip(kindcounts,meta['kind_counts'])]
        for reason in reasons:
            assert not all(small['key'][q]==c for c,q in reason['bindings'])
            hist[len(reason['bindings'])]+=1
        proofs.append(dict(job=job['job'],**meta,sha256=sha(path)))
    assert not(HERE/'control_worker.json').exists()
    assert all('guide'not in json.loads((HERE/(tag+'_request.json')).read_bytes())for tag in ['small','control'])
    # Conservative union bound in the unconstrained29! key universe only.
    mass=sum((Fraction(count,math.perm(29,size))for size,count in hist.items()),Fraction())
    summary=dict(status=outcome['status'],worker_seconds=worker['seconds'],nodes=sum(j['nodes']for j in worker['jobs']),
        node_capped_jobs=sum(j['status']==2 and j['nodes']>req['nodes']for j in worker['jobs']),
        time_capped_jobs=sum(j['status']==2 and j['nodes']<=req['nodes']for j in worker['jobs']),
        exhausted_jobs=sum(j['status']==0 for j in worker['jobs']),learned=sum(j['learned']for j in worker['jobs']),
        learning_hits=sum(j['learning_hits']for j in worker['jobs']),kind_counts=kindcounts,
        nogood_size_histogram=dict(sorted(hist.items())),unconstrained29factorial_union_bound_float=float(min(mass,1)))
    paths=[HERE/name for name in ['check.py','proofs.py','result.json','preflight.json','known.json','small_worker.json','small_outcome.json','small.log','build.json']]
    paths+=list(HERE.glob('*_proof*.bin'))+list(HERE.glob('*_suffix.bin'))
    audit=dict(status='PASS',tiny_root_permutations=total,tiny_nogoods=tinyproofs,tiny_consistent_completions=completions,
        all_retained_proofs=proofs,summary=summary,actual_fit=False,full83_fit=False,
        all_recorded_reasons_replayed=True,not_every_runtime_learning_hit_independently_replayed=True,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',summary=summary,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
