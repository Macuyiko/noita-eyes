import itertools,json,math,time
import numpy as np
from core import HERE,ROOT,call,loadlib,sha,decode,encrypt,check_suffix

def independent_decode(rows,key,param):
    p,d,s,k=param;words=[]
    for row in rows:
        locations={c:q for q,c in enumerate(key)};word=[];clock=0
        for c in row:
            x=locations[c];h=(x+clock)%p
            if h>=k:return None
            word.append(h);y=(x+d)%p;other=next(c0 for c0,q in locations.items()if q==y)
            locations[c]=y;locations[other]=x;clock=(clock+s)%p
        words.append(word)
    return words

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    assert result['actual_fit']is False
    for report in [result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    build=json.loads((HERE/'build.json').read_bytes())
    assert sha(HERE/'search.c')==build['source_sha256']and sha(HERE/'search.dll')==build['dll_sha256']
    total=0;lib=loadlib();tiny=[]
    for i,rec in enumerate(pre['cases']):
        fixture=rec['fixture'];rows=fixture['rows'];param=fixture['parameter'];p=param[0]
        expected=bytearray(math.factorial(p))
        for rank,key in enumerate(itertools.permutations(range(p))):
            total+=1
            if independent_decode(rows,key,param)is not None:expected[rank]=1
        assert sum(expected)==rec['valid_keys']
        # Rerun both native search modes and complete partition root masks.
        for prune in [False,True]:
            native=call(lib,rows,param,enumerate=True,prune=prune)
            assert native['status']in [0,1]and native['mask']==expected
        assert check_suffix(HERE/f'tiny{i}_suffix.bin',rows,param)==rec['suffix']
        tiny.append(dict(index=i,valid_keys=int(sum(expected))))
    assert total==pre['root_permutations']==16230
    f=pre['cases'][0]['fixture'];pieces=[call(lib,f['rows'],f['parameter'],enumerate=True,job=j,jobs=16)for j in range(16)]
    coverage=np.array([list(r['mask'])for r in pieces],dtype=np.int32).sum(axis=0)
    assert np.all(coverage<=1) and int(coverage.sum())==pre['cases'][0]['valid_keys']
    known=json.loads((HERE/'known.json').read_bytes());small=json.loads((ROOT/'experiments/naugam_flow29/controls.json').read_bytes())[0]
    source=json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    import hashlib
    digest=lambda o:hashlib.sha256(json.dumps(o,separators=(',',':')).encode()).hexdigest()
    for item,key,words in [(known[0],small['key'],[w[:87]for w in small['words']]),(known[1],source['key'],source['inputs'])]:
        tag=item['tag'];req=json.loads((HERE/(tag+'_request.json')).read_bytes())
        assert set(req)=={'rows','parameter','seconds','nodes','jobs'}and req['jobs']==16
        assert independent_decode(req['rows'],key,req['parameter'])==words
        assert encrypt(words,key,req['parameter'])==req['rows']
        assert digest(key)==item['key_hash']and digest(words)==item['inputs_hash']
        assert check_suffix(HERE/(tag+'_suffix.bin'),req['rows'],req['parameter'])==item['suffix']
    outcomes=[]
    for rec in result['outcomes']:
        tag=rec['tag'];req=json.loads((HERE/(tag+'_request.json')).read_bytes());worker=json.loads((HERE/(tag+'_worker.json')).read_bytes())
        assert not rec['external_guard']
        assert len(worker['jobs'])==16 and {r['job']for r in worker['jobs']}==set(range(16))
        if worker['status']=='UNKNOWN':
            assert any(r['status']==2 for r in worker['jobs'])and not any(r['keys']or r['first_key']for r in worker['jobs'])
        assert all(r['nodes']<=req['nodes']+1 for r in worker['jobs'])
        assert worker['status']==rec['status']and worker['seconds']<req['seconds']+1
        if worker['first_key']is not None:
            returned=worker['first_key'];words=independent_decode(req['rows'],returned,req['parameter']);assert words is not None
            expectedkey=small['key']if tag=='small'else source['key']
            assert rec['key_equal']==(returned==expectedkey)
        outcomes.append(dict(tag=tag,status=rec['status'],worker_seconds=worker['seconds'],
            total_nodes=sum(r['nodes']for r in worker['jobs']),capped_jobs=sum(r['status']==2 for r in worker['jobs']),
            exhausted_jobs=sum(r['status']==0 for r in worker['jobs']),strict_gate_pass=rec['strict_gate_pass']))
    assert len(outcomes)==1 and outcomes[0]['tag']=='small'and not outcomes[0]['strict_gate_pass']
    assert not(HERE/'control_worker.json').exists()
    paths=[HERE/name for name in ['check.py','result.json','known.json','small_worker.json','small_outcome.json','small.log','preflight.json','build.json']]
    paths+=list(HERE.glob('*_suffix.bin'))
    audit=dict(status='PASS',tiny_root_permutations=total,tiny_cases=tiny,partition16_disjoint_union=True,
        full_suffix_entries=sum(r['suffix']['entries']for r in known),outcomes=outcomes,actual_fit=False,full83_fit=False,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',outcomes=outcomes,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
