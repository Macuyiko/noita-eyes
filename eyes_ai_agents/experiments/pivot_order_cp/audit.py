import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
DEPENDENCY=ROOT/'experiments/pivot_order_recovery/audit.py'
spec=importlib.util.spec_from_file_location('independent_position_replay',DEPENDENCY)
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)


def decode(rows,labels,deck):
    pairs=list(itertools.combinations(range(13),2));heads=list(itertools.combinations(range(1,13),2))
    inverse={eye:i for i,eye in enumerate(labels)};answers=[]
    for row in rows:
        position=[deck.index(card) for card in range(13)];ops=[]
        for eye in row:
            value=inverse[eye]
            if value>=78:
                ops.append(66+value-78)
                continue
            a,b=pairs[value];i,j=sorted((position[a],position[b]))
            assert i>0
            left=position.index(i);right=position.index(j);pivot=position.index(0)
            ops.append(heads.index((i,j)))
            position[left]=0;position[right]=i;position[pivot]=j
        answers.append(ops)
    return answers


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for path,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];lengths=[len(full[n]) for n in names]
    assert sum(lengths)==1036
    assert d['train_panels']==[0,1,2,6,7,8] and d['reserve_panels']==[3,4,5]
    positives=negatives=keys=0
    for c in d['tiny']:
        valid=[]
        for deck in itertools.permutations(range(c['n'])):
            keys+=1
            if A.replay(deck,c['rows']) is not None:
                valid.append(deck)
        truth=bool(valid);r=c['result']
        assert truth==c['truth'] and (r['status'] in ('FEASIBLE','OPTIMAL'))==truth
        assert r['model_validation']==''
        if truth:
            assert tuple(r['deck']) in valid;positives+=1
        else:
            assert r['status']=='INFEASIBLE';negatives+=1
    train_cells=reserve_cells=source_cells=0;bindings=[]
    assert len(d['controls'])==4
    for c in d['controls']:
        src=c['source'];labels,deck,inputs,rows=A.source(src['seed'],lengths)
        assert labels==src['labels'] and deck==src['deck'] and inputs==src['inputs'] and rows==src['rows']
        assert A.digest(rows)==src['source_sha256'] and A.digest(inputs)==src['input_sha256']
        assert A.digest(dict(labels=labels,deck=deck))==src['key_sha256']
        r=c['result'];assert r['status'] in ('OPTIMAL','FEASIBLE') and r['seconds']<60 and r['model_validation']==''
        found=r['deck'];assert sorted(found)==list(range(13)) and found==deck and r['exact_original_deck']
        train=decode([rows[p] for p in d['train_panels']],labels,found)
        reserve=decode([rows[p] for p in d['reserve_panels']],labels,found)
        assert train==r['train_decoded']==[inputs[p] for p in d['train_panels']]
        assert reserve==r['reserve_decoded']==[inputs[p] for p in d['reserve_panels']]
        assert r['reserve_exact']
        train_cells+=sum(map(len,train));reserve_cells+=sum(map(len,reserve));source_cells+=sum(map(len,rows))
        bindings.append(dict(seed=src['seed'],recovered_key_sha256=A.digest(dict(labels=labels,deck=found)),seconds=r['seconds']))
    assert d['gate_pass'] and d['actual_fits']==0
    report=dict(status='PASS',tiny_cases=len(d['tiny']),tiny_positive=positives,tiny_negative=negatives,
                exhaustive_tiny_decks=keys,independent_source_moves=source_cells,
                exact_frozen_reserve_inputs=reserve_cells,exact_train_inputs=train_cells,
                bindings=bindings,large_solver_search_independently_replayed=False,
                independent_physical_audit_sha256=hashlib.sha256(DEPENDENCY.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
