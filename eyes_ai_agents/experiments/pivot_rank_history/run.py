import hashlib
import itertools
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def carriers(outputs,n,head):
    root = head
    transport = list(range(n))
    sequence = []
    for c in outputs:
        if c >= n:
            sequence.append(c)
            continue
        if c == head:
            return None
        chosen = transport[c]
        sequence.append(chosen)
        transport[head],transport[c] = chosen,root
        head = c
    return sequence


def check(panels,blocks):
    n = len(blocks)-1
    classes = {x:j for j,block in enumerate(blocks[:-1]) for x in block}
    classes.update({x:n+j for j,x in enumerate(blocks[-1])})
    outputs = [classes[x] for x in panels['E2'][1:]]
    records = []
    for h in range(n):
        seq = carriers(outputs,n,h)
        if seq is None:
            records.append({'pivot':h,'status':'PIVOT_TABOO'})
            continue
        mismatch = next((k for k in range(31) if seq[39+k] != seq[74+k]),None)
        records.append({'pivot':h,'status':'PASS' if mismatch is None else 'RANK_CONFLICT',
                        'first_conflict':None if mismatch is None else
                        {'positions':[40+mismatch,75+mismatch],
                         'carriers':[seq[39+mismatch],seq[74+mismatch]]}})
    survivors = [r['pivot'] for r in records if r['status'] == 'PASS']
    return {'status':'RANK_COMPATIBLE' if survivors else 'FROZEN_PARTITION_REJECTED',
            'surviving_pivots':survivors,'pivots':records}


def preflight():
    digest = hashlib.sha256(); words = steps = 0
    for n in (2,3,4):
        for initial in itertools.permutations(range(n)):
            for word in itertools.product(range(1,n+2),repeat=4):
                deck = list(initial); outputs = []; expected = []
                for p in word:
                    if p >= n:
                        outputs.append(p); expected.append(p)
                    else:
                        outputs.append(deck[p]); expected.append(initial[p])
                        deck[0],deck[p] = deck[p],deck[0]
                sequence = carriers(outputs,n,initial[0])
                assert sequence == expected
                digest.update(bytes([n,*initial,*word,*outputs,*sequence])); words += 1; steps += 4
    return {'words':words,'steps':steps,'receipt_sha256':digest.hexdigest()}


def main():
    start = time.monotonic()
    calibration = preflight()
    prior = json.loads((ROOT/'experiments/joint_card_entry/result.json').read_text())
    sources = json.loads((ROOT/'experiments/joint_card_entry/sources.json').read_text())
    controls = []
    for s,phase in zip(sources,prior['controls'],strict=True):
        truth = check(s['panels'],s['blocks'])
        # Body starts after genuine first source operation. Recover its pivot
        # directly from source first output unless that output is auxiliary.
        first = s['chart'].index(s['panels']['E2'][0])
        body_pivot = first//3 if first < 81 else s['initials']['E2'][0][0]
        assert body_pivot in truth['surviving_pivots']
        fitted = check(s['panels'],phase['trace'][-1]['fit']['blocks'])
        controls.append({'seed':s['seed'],'body_pivot':body_pivot,'truth':truth,'fitted':fitted})
    panels = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,panels.values())) == 1036
    actual = check(panels,prior['actual']['trace'][-1]['fit']['blocks'])
    paths = [ROOT/'data/corpus.json',ROOT/'experiments/joint_card_entry/result.json',
             ROOT/'experiments/joint_card_entry/sources.json',HERE/'PLAN.md',HERE/'run.py']
    result = {'calibration':calibration,'controls':controls,'actual':actual,
              'frozen_key_sha256':prior['actual']['trace'][-1]['fit']['witness_sha256'],
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result['calibration']))
    print(json.dumps({'actual':actual,'controls':[{'truth':c['truth']['surviving_pivots'],'fitted':c['fitted']['surviving_pivots']} for c in controls], 'seconds':result['seconds']}))


if __name__ == '__main__':
    main()
