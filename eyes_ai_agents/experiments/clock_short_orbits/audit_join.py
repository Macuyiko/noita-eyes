from hashlib import sha256
import json
from pathlib import Path

from join_many import payload
from run import HERE


def sha(blob):
    return sha256(blob).hexdigest()


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(blob)['full']
    assert sum(map(len,full.values()))==1036
    inventory=(HERE/'audit.json').read_bytes()
    joined=(HERE/'many.json').read_bytes()
    old,new=json.loads(inventory),json.loads(joined)
    assert new['corpus_sha256']==sha(blob)
    assert new['inventory_audit_sha256']==sha(inventory)
    assert new['driver_sha256']==sha((HERE/'join_many.py').read_bytes())
    code=(HERE/'join.cpp').read_text().replace('int main(','int single_inventory_main(')
    target='            auto& layout=p.layouts[m];'
    assert code.count(target)==1
    code=code.replace(target,'            if (Clock::now()>=deadline) return 2;\n'+target)
    assert new['generated_sha256']==sha((code+'\n'+(HERE/'many.inc').read_text()).encode())
    result=[]
    for proven,case in zip(old['optimal_inventory_checks'],new['queries'],strict=True):
        reset=proven['offset']
        assert case['offset']==reset
        assert all(q['complete'] for q in case['types'])
        rows=[r[reset:] for r in full.values()]
        assert [r['types'] for r in case['trials']]==proven['inventories']
        assert case['input_sha256']==sha(payload(rows,proven['inventories']))
        assert all(t['status']=='NO' for t in case['trials'])
        result.append(dict(offset=reset,orbit_types=len(case['types']),
                           joined=len(case['trials']),lower=proven['lower']+1,
                           joined_nodes=sum(t['nodes'] for t in case['trials'])))
    plant=json.loads((HERE/'result.json').read_bytes())['controls'][0]
    witness=new['controls']['trials'][0]['witness']
    assert sorted(c for p in witness for c in p['deck'])==list(range(83))
    order={c:(p,r) for p,deck in enumerate(witness) for r,c in enumerate(deck['deck'])}
    for row in plant['rows']:
        for t,label in enumerate(row):
            p,r=order[label]
            cycle=witness[p]['deck']
            h=(r-t)%len(cycle)
            assert h in witness[p]['heads'] and cycle[(h+t)%len(cycle)]==label
    final=dict(inventory_receipt_sha256=sha(inventory),join_receipt_sha256=sha(joined),
               implanted_deck_sha256=sha(json.dumps(witness).encode()),bounds=result)
    (HERE/'final_audit.json').write_text(json.dumps(final,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(final,indent=2))


if __name__=='__main__':
    main()
