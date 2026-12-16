import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
TRAIN=[0,1,2,6,7,8]; RESERVE=[3,4,5]
WORDS=[(2,38,2,73,32),(6,56,8,57,33),(6,67,7,70,34)]

def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def decode(rows,key,param):
    p,d,s,k=param; assert sorted(key)==list(range(p)); out=[]
    for row in rows:
        deck=key[:]; heads=[]
        for c in row:
            head=deck.index(c)
            if head>=k: return None
            heads.append(head); partner=(head+d)%p
            deck[head],deck[partner]=deck[partner],deck[head]
            deck=deck[(p-s)%p:]+deck[:(p-s)%p]
        out.append(heads)
    return out

def check_fit(result,rows,param,words):
    assert result['input_sha256']==digest(rows) and result['parameter']==list(param)
    assert result['words']==[list(q) for q in words] and result['hints']==0
    if 'key' in result:
        ops=decode(rows,result['key'],param); assert ops==result['decoded'] and ops is not None
        assert digest(result['key'])==result['key_freeze_sha256']
        for a,u,b,v,l in words: assert ops[a][u+1:u+l]==ops[b][v+1:v+l]
    else: assert result['status'] in ['unsat','unknown']

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    small=json.loads((HERE/'preflight.json').read_bytes()); candidates=0
    for case in small:
        rows,param,words=case['rows'],case['parameter'],case['words']; valid=0
        for key in itertools.permutations(range(param[0])):
            candidates+=1; ops=decode(rows,list(key),param)
            valid+=ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in words)
        assert valid==case['valid_key_count']; assert ('key' in case['result'])==bool(valid)
        check_fit(case['result'],rows,param,words)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in NAMES]
    assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    # Independently enumerate prefix tuples and union only the hypothesized heads.
    prefixes=[()]; ids={():0}; paths=[]
    for row in rows:
        path=[]
        for j in range(1,len(row)+1):
            q=tuple(row[:j])
            if q not in ids: ids[q]=len(prefixes); prefixes.append(q)
            path.append(ids[q])
        paths.append(path)
    groups=[{i} for i in range(len(prefixes))]
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=paths[a][u+j],paths[b][v+j]; both=groups[x]|groups[y]
            for member in both: groups[member]=both
    root={i:min(groups[i]) for i in range(1,len(prefixes))}
    neighbors={i:set() for i in set(root.values())}; sibling={}
    for q,i in ids.items():
        if q: sibling.setdefault(q[:-1],[]).append(root[i])
    for cs in sibling.values():
        assert len(cs)==len(set(cs))
        for c in cs: neighbors[c].update(set(cs)-{c})
    rng=random.Random(668000); key=rng.sample(range(83),83); draws={}; chosen={}
    for c in sorted(neighbors):
        draws[c]=rng.randrange(41); forbidden={chosen[j] for j in neighbors[c] if j in chosen}
        head_candidates=[(draws[c]+offset)%41 for offset in range(41)]
        chosen[c]=next(h for h in head_candidates if h not in forbidden)
    inputs=[[chosen[root[i]] for i in path] for path in paths]
    src=json.loads((HERE/'source.json').read_bytes())
    assert src['seed']==668000 and src['key']==key and src['inputs']==inputs
    assert src['draws']==[list(q) for q in sorted(draws.items())] and src['chosen']==[list(q) for q in sorted(chosen.items())]
    assert digest(key)==src['key_sha256'] and digest(inputs)==src['input_sha256'] and digest(src['rows'])==src['source_sha256']
    assert decode(src['rows'],key,(83,33,8,41))==inputs
    # Equality of complete prefix paths, not just marginal collision counts.
    generated={}; next_id=0; source_paths=[]
    for row in src['rows']:
        path=[]
        for j in range(1,len(row)+1):
            q=tuple(row[:j])
            if q not in generated: next_id+=1; generated[q]=next_id
            path.append(generated[q])
        source_paths.append(path)
    assert source_paths==paths
    coverage=dict(full_eyes=len({c for row in src['rows'] for c in row}),train_eyes=len({c for p in TRAIN for c in src['rows'][p]}),train_heads=len({h for p in TRAIN for h in inputs[p]}))
    assert coverage==src['coverage']
    admitted=coverage['full_eyes']==83 and coverage['train_eyes']>=82 and coverage['train_heads']==41
    assert receipt['coverage_admitted']==admitted; gate=False
    if admitted:
        local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        control=json.loads((HERE/'control.json').read_bytes()); r=control['result']
        check_fit(r,[src['rows'][p] for p in TRAIN],(83,33,8,41),words)
        assert r['threads']==16 and r['budget']==600 and r['seed']==668
        mapping=None
        if 'key' in r:
            pairs={}; inverse={}; consistent=True
            for p,rr in zip(TRAIN,r['decoded']):
                for a,b in zip(rr,inputs[p]):
                    if a in pairs and pairs[a]!=b or b in inverse and inverse[b]!=a: consistent=False
                    pairs[a]=b; inverse[b]=a
            if consistent: mapping=pairs
        pairs=sorted(mapping.items()) if mapping is not None else None
        assert control['alignment']==([list(q) for q in pairs] if pairs is not None else None)
        assert digest(pairs)==control['alignment_freeze_sha256']
        decoded=decode(src['rows'],r['key'],(83,33,8,41)) if 'key' in r else None
        aligned=[[mapping.get(h) for h in decoded[p]] for p in RESERVE] if decoded is not None and mapping is not None else None
        gate=aligned==[inputs[p] for p in RESERVE]
        assert control['full_decoded']==decoded and control['aligned_reserve']==aligned and control['gate_pass']==gate
        if gate:
            target=json.loads((HERE/'target.json').read_bytes()); r=target['result']
            check_fit(r,[rows[p] for p in TRAIN],(83,33,8,41),words)
            assert target['full_decoded']==(decode(rows,r['key'],(83,33,8,41)) if 'key' in r else None)
    assert receipt['gate_pass']==gate and receipt['target_admitted']==gate
    assert (HERE/'target.json').exists()==gate
    assert candidates==30960
    out=dict(status='PASS',tiny_cases=len(small),exhaustive_key_candidates=candidates,source_physical_cells=sum(map(len,inputs)),
        coverage=coverage,source_gate_pass=gate,target_admitted=gate,receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
        audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
