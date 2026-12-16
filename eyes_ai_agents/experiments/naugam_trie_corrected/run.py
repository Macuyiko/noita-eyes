import hashlib
import importlib.util
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
ENCODER=ROOT/'experiments/naugam_trie_recovery/run.py'
spec=importlib.util.spec_from_file_location('frozen_folded_encoder',ENCODER); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)

def source(rows):
    rng=random.Random(666000); key=rng.sample(range(83),83); tr=P.tree(rows); n=len(tr['children']); parent=list(range(n))
    def root(v):
        while parent[v]!=v: parent[v]=parent[parent[v]]; v=parent[v]
        return v
    for a,u,b,v,l in P.WORDS:
        for j in range(1,l):
            x,y=root(tr['paths'][a][u+j]),root(tr['paths'][b][v+j]); parent[max(x,y)]=min(x,y)
    classes=sorted({root(v) for v in range(1,n)}); adjacency={c:set() for c in classes}
    for children in tr['children']:
        sibling=[root(v) for v in children.values()]; assert len(set(sibling))==len(sibling)
        for c in sibling: adjacency[c].update(v for v in sibling if v!=c)
    degree=max(map(len,adjacency.values())); assert degree<41
    draws={}; heads={}
    for c in classes:
        draws[c]=rng.randrange(41); forbidden={heads[v] for v in adjacency[c] if v in heads}
        heads[c]=next((draws[c]+offset)%41 for offset in range(41) if (draws[c]+offset)%41 not in forbidden)
    inputs=[[heads[root(v)] for v in path] for path in tr['paths']]; generated=[]
    for ops in inputs:
        deck=key[:]; row=[]
        for h in ops:
            row.append(deck[h]); j=(h+33)%83; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]
        generated.append(row)
    assert P.decode(generated,key,(83,33,8,41))==inputs and P.tree(generated)['paths']==tr['paths']
    for a,u,b,v,l in P.WORDS: assert inputs[a][u+1:u+l]==inputs[b][v+1:v+l]
    coverage=dict(full_eyes=len({v for row in generated for v in row}),train_eyes=len({v for p in P.TRAIN for v in generated[p]}),
                  train_heads=len({v for p in P.TRAIN for v in inputs[p]}))
    return dict(seed=666000,rows=generated,inputs=inputs,key=key,draws=sorted(draws.items()),chosen=sorted(heads.items()),
                graph_max_degree=degree,classes=len(classes),coverage=coverage,full_topology_exposed=True,no_native_generation=True,
                source_sha256=P.digest(generated),input_sha256=P.digest(inputs),key_sha256=P.digest(key))

def main():
    small=P.preflight(); (HERE/'preflight.json').write_text(json.dumps(small,indent=2)+'\n'); print('12 frozen tiny oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in P.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=source(rows); (HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n'); print('source coverage',src['coverage'],'degree',src['graph_max_degree'],flush=True)
    coverage_ok=src['coverage']['full_eyes']==83 and src['coverage']['train_eyes']>=82 and src['coverage']['train_heads']==41
    control=target=None; gate=False
    if coverage_ok:
        local={p:i for i,p in enumerate(P.TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in P.WORDS]
        r=P.fit([src['rows'][p] for p in P.TRAIN],(83,33,8,41),words); mapping=None
        if 'key' in r:
            forward={}; back={}; valid=True
            for p,rr in zip(P.TRAIN,r['decoded']):
                for a,b in zip(rr,src['inputs'][p]):
                    if a in forward and forward[a]!=b or b in back and back[b]!=a: valid=False
                    forward[a]=b; back[b]=a
            if valid: mapping=forward
        pairs=sorted(mapping.items()) if mapping is not None else None; frozen=P.digest(pairs)
        decoded=P.decode(src['rows'],r['key'],(83,33,8,41)) if 'key' in r else None
        aligned=[[mapping.get(v) for v in decoded[p]] for p in P.RESERVE] if decoded is not None and mapping is not None else None
        assert P.digest(pairs)==frozen; gate=aligned==[src['inputs'][p] for p in P.RESERVE]
        control=dict(result=r,alignment=pairs,alignment_freeze_sha256=frozen,full_decoded=decoded,aligned_reserve=aligned,gate_pass=gate)
        (HERE/'control.json').write_text(json.dumps(control,indent=2)+'\n'); print('control',r['status'],round(r['seconds'],3),'gate',gate,flush=True)
        if gate:
            r=P.fit([rows[p] for p in P.TRAIN],(83,33,8,41),words)
            target=dict(result=r,full_decoded=P.decode(rows,r['key'],(83,33,8,41)) if 'key' in r else None,retrospective=True)
            (HERE/'target.json').write_text(json.dumps(target,indent=2)+'\n'); print('target',r['status'],round(r['seconds'],3),flush=True)
    paths=[ROOT/'data/corpus.json',ENCODER,HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json']
    if control is not None: paths.append(HERE/'control.json')
    if target is not None: paths.append(HERE/'target.json')
    (HERE/'result.json').write_text(json.dumps(dict(coverage_admitted=coverage_ok,gate_pass=gate,target_admitted=target is not None,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')

if __name__=='__main__': main()
