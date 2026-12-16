import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
DEPENDENCY=ROOT/'experiments/pivot_order_recovery/audit.py'
spec=importlib.util.spec_from_file_location('independent_physical_audit',DEPENDENCY)
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for path,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];lengths=[len(full[n]) for n in names]
    assert sum(lengths)==1036
    assert d['train_panels']==[0,1,2,6,7,8] and d['reserve_panels']==[3,4,5]
    positive=negative=keys=0
    for c in d['tiny']:
        valid=[]
        for deck in itertools.permutations(range(c['n'])):
            keys+=1
            if A.replay(deck,c['rows']) is not None:
                valid.append(deck)
        truth=bool(valid)
        assert truth==c['truth'] and c['result']['status']==('WITNESS' if truth else 'EXHAUSTED')
        if truth:
            assert tuple(c['result']['deck']) in valid;positive+=1
        else:
            negative+=1
    pairs=list(itertools.combinations(range(13),2))
    for c in d['controls']:
        src=c['source'];labels,deck,inputs,rows=A.source(src['seed'],lengths)
        assert labels==src['labels'] and deck==src['deck'] and inputs==src['inputs'] and rows==src['rows']
        assert A.digest(rows)==src['source_sha256'] and A.digest(inputs)==src['input_sha256']
        assert A.digest(dict(labels=labels,deck=deck))==src['key_sha256']
        inverse={x:i for i,x in enumerate(labels)}
        pair_rows=[[pairs[inverse[x]] for x in row if inverse[x]<78] for row in rows]
        assert A.replay(deck,pair_rows)==[[x for x in ops if x<66] for ops in inputs]
        r=c['result']
        assert r['status']=='UNKNOWN' and r['nodes']==200001 and r['seconds']<60 and not r['reserve_exact']
    assert not d['gate_pass'] and d['actual_fits']==0
    report=dict(status='PASS',tiny_cases=len(d['tiny']),tiny_positive=positive,tiny_negative=negative,
                exhaustive_tiny_decks=keys,independent_source_moves=4144,control_node_caps=4,
                search_trees_independently_replayed=False,
                independent_physical_audit_sha256=hashlib.sha256(DEPENDENCY.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
