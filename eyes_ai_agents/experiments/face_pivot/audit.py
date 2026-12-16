import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def slots(state):
    n = len(state)
    return [3*card+(phase+f)%3 for card,phase in state for f in range(3)]+[3*n,3*n+1]


def forward(array,selector):
    head = selector+3
    output = array[head]
    if head < len(array)-2:
        start = head-head%3
        pivot = array[:3]
        packet = array[start:start+3]
        array[:3] = packet[1:]+packet[:1]
        array[start:start+3] = pivot
    return output


def unstep(array,selector):
    head = selector+3
    if head < len(array)-2:
        start = head-head%3
        pivot,packet = array[:3],array[start:start+3]
        array[:3] = packet
        array[start:start+3] = pivot[-1:]+pivot[:-1]


def screen(panels,blocks):
    membership = {x:j for j,b in enumerate(blocks[:-1]) for x in b}
    auxiliary = set(blocks[-1]); violations = []; pairs = 0
    for name,row in panels.items():
        kept = [(p,row[p]) for p in range(1,len(row)) if row[p] not in auxiliary]
        pairs += max(0,len(kept)-1)
        for (p,x),(q,y) in zip(kept,kept[1:]):
            if membership[x] == membership[y]:
                violations.append({'panel':name,'start':p,'end':q+1,'first':x,'second':y,
                                   'block':membership[x],'auxiliary_gap':row[p+1:q],'immediate':q == p+1})
    return {'normal_pairs':pairs,'violations':violations}


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == h
    digest = hashlib.sha256(); cases = covariance = 0
    for n in (2,3):
        states = [list(zip(cards,faces)) for cards in itertools.permutations(range(n))
                  for faces in itertools.product(range(3),repeat=n)]
        for state in states:
            initial = slots(state)
            for word in itertools.product(range(3*(n-1)+2),repeat=3):
                a = initial[:]
                output = [forward(a,x) for x in word]
                decoded = []; again = initial[:]
                for code in output:
                    head = again.index(code)
                    assert head >= 3
                    selector = head-3
                    decoded.append(selector); assert forward(again,selector) == code
                assert decoded == list(word) and again == a
                final = [(a[3*j]//3,a[3*j]%3) for j in range(n)]
                for selector in reversed(word):
                    unstep(a,selector)
                assert a == initial
                record = [n]+[x for pair in state for x in pair]+list(word)+output+[x for pair in final for x in pair]
                digest.update(bytes(record)); cases += 1
        for state_a in states:
            for state_b in states:
                a,b = slots(state_a),slots(state_b)
                rename = dict(zip(a,b))
                for selector in range(3*(n-1)+2):
                    c,d = a[:],b[:]
                    out_c,out_d = forward(c,selector),forward(d,selector)
                    assert rename[out_c] == out_d and [rename[x] for x in c] == d
                    covariance += 1
    assert cases == r['preflight']['cases'] == 85194
    assert covariance == r['preflight']['equivariance'] == 211572
    assert digest.hexdigest() == r['preflight']['receipt_sha256']
    blocks = [[3*j+f for f in range(3)] for j in range(27)]+[[81,82]]
    for case in r['controls']:
        for name,word in case['inputs'].items():
            a = slots(case['initials'][name])
            assert [forward(a,x) for x in word] == case['panels'][name]
        assert screen(case['panels'],blocks) == case['positive'] and not case['positive']['violations']
        name,pos,value = case['mutation']
        mutated = {name:row[:] for name,row in case['panels'].items()}
        mutated[name][pos] = value
        assert screen(mutated,blocks) == case['negative'] and case['negative']['violations']
        double_count = lambda panels:sum(x == y for row in panels.values() for x,y in zip(row,row[1:]))
        assert double_count(mutated) == double_count(case['panels']) == case['literal_double_count']
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    old = json.loads((ROOT/'experiments/uniform81_blocks/result.json').read_text())
    key = old['outcomes']['27x3']['actual_fit']
    assert key['witness_sha256'] == r['frozen_witness_sha256']
    assert screen(corpus,key['blocks']) == r['actual']
    assert r['status'] == 'FROZEN_CHART_REJECTED' and len(r['actual']['violations']) == 24
    out = {'status':'PASS','exhaustive_words':cases,'equivariance_cases':covariance,
           'positive_controls':16,'negative_controls':16,'actual_certificates':24,
           'result_sha256':hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
           'auditor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
