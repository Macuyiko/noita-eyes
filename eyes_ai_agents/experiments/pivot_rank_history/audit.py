import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def physical(outputs,n,pivot):
    initial = [pivot]+[x for x in range(n) if x != pivot]
    deck = initial[:]
    trace = []
    for c in outputs:
        if c >= n:
            trace.append(c)
        else:
            slot = deck.index(c)
            if slot == 0:
                return None
            trace.append(initial[slot])
            deck[slot],deck[0] = deck[0],deck[slot]
    return trace


def check(panels,blocks,record):
    n = len(blocks)-1
    card = {x:j for j,block in enumerate(blocks[:-1]) for x in block}
    card.update({x:n+j for j,x in enumerate(blocks[-1])})
    out = [card[x] for x in panels['E2'][1:]]
    survivors = []
    for h,r in enumerate(record['pivots']):
        assert r['pivot'] == h
        slots = physical(out,n,h)
        if slots is None:
            assert r['status'] == 'PIVOT_TABOO'
            continue
        mismatches = [k for k in range(31) if slots[k+39] != slots[k+74]]
        if not mismatches:
            assert r['status'] == 'PASS' and r['first_conflict'] is None
            survivors.append(h)
        else:
            k = mismatches[0]
            assert r['status'] == 'RANK_CONFLICT'
            assert r['first_conflict'] == {'positions':[k+40,k+75],'carriers':[slots[k+39],slots[k+74]]}
    assert record['surviving_pivots'] == survivors
    assert record['status'] == ('RANK_COMPATIBLE' if survivors else 'FROZEN_PARTITION_REJECTED')


def main():
    result = json.loads((HERE/'result.json').read_text())
    for name,digest in result['hashes'].items():
        assert sha(ROOT/name) == digest
    digest = hashlib.sha256(); words = steps = 0
    for n in (2,3,4):
        for initial in itertools.permutations(range(n)):
            for word in itertools.product(range(1,n+2),repeat=4):
                deck = list(initial); outputs = []
                for position in word:
                    outputs.append(deck[position] if position < n else position)
                    if position < n:
                        deck[0],deck[position] = deck[position],deck[0]
                actual = physical(outputs,n,initial[0])
                assert actual == [initial[p] if p < n else p for p in word]
                digest.update(bytes([n,*initial,*word,*outputs,*actual])); words += 1; steps += 4
    assert result['calibration'] == {'words':words,'steps':steps,'receipt_sha256':digest.hexdigest()}
    prior = json.loads((ROOT/'experiments/joint_card_entry/result.json').read_text())
    sources = json.loads((ROOT/'experiments/joint_card_entry/sources.json').read_text())
    for s,phase,control in zip(sources,prior['controls'],result['controls'],strict=True):
        check(s['panels'],s['blocks'],control['truth'])
        check(s['panels'],phase['trace'][-1]['fit']['blocks'],control['fitted'])
        initial = s['initials']['E2']
        c = initial[0][0] if s['inputs']['E2'][0] >= 78 else initial[1+s['inputs']['E2'][0]//3][0]
        assert c == control['body_pivot'] and c in control['truth']['surviving_pivots']
    panels = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,panels.values())) == 1036
    f = prior['actual']['trace'][-1]['fit']
    assert result['frozen_key_sha256'] == f['witness_sha256']
    check(panels,f['blocks'],result['actual'])
    out = {'status':'PASS','physical_words':words,'physical_steps':steps,
           'actual_surviving_pivots':result['actual']['surviving_pivots'],
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
