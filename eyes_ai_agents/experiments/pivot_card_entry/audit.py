import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
           ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(state):
    return [3*c+(o+k)%3 for c,o in state for k in range(3)]+[6,7]


def forward(a,selector):
    head = selector+3; output = a[head]
    if head < 6:
        packet,pivot = a[3:6],a[:3]
        a[:3],a[3:6] = packet[1:]+packet[:1],pivot
    return output


def check(panels,blocks,result):
    membership = {x:b for b,block in enumerate(blocks) for x in block}
    n = len(blocks)-1; failures = 0
    for j,((a,s,e,b,t),record) in enumerate(zip(WINDOWS,result['entries'],strict=True)):
        p = next(p for p in reversed(range(1,s)) if membership[panels[a][p]] != n)
        q = next(q for q in reversed(range(1,t)) if membership[panels[b][q]] != n)
        x,y = panels[a][p],panels[b][q]
        assert record['first'] == [a,p,x] and record['second'] == [b,q,y]
        assert record['first_aux_gap'] == panels[a][p+1:s] and record['second_aux_gap'] == panels[b][q+1:t]
        assert all(membership[v] == n for v in record['first_aux_gap']+record['second_aux_gap'])
        assert record['entry_cards'] == [membership[x],membership[y]]
        mapping = dict(zip(panels[a][s:e],panels[b][t:t+e-s]))
        required = {(membership[u],membership[v]) for u,v in mapping.items() if membership[u] != n}
        constraints = required | {(membership[x],membership[y])}
        sources = {u for u,v in constraints}; targets = {v for u,v in constraints}
        possible = len(sources) == len(targets) == len(constraints)
        assert possible == (record['status'] == 'EXTENDS')
        if possible:
            completion = result['quotient_completions'][j]
            assert sorted(completion[:-1]) == list(range(n)) and completion[-1] == n
            assert all(completion[u] == v for u,v in constraints)
        else:
            failures += 1
            u,v = record['raw_edge']
            assert mapping[u] == v
            assert record['conflicting_card_edge'] == [membership[u],membership[v]]
            if record['status'] == 'SOURCE_CONFLICT':
                assert membership[u] == membership[x] and membership[v] != membership[y]
            else:
                assert membership[v] == membership[y] and membership[u] != membership[x]
    assert (failures == 0) == (result['status'] == 'ENTRY_COMPATIBLE')
    return failures


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    count = 0
    for n in (2,3,4):
        ps = list(itertools.permutations(range(n)))
        for p in ps:
            for mask in range(1<<n):
                pairs = [(x,p[x]) for x in range(n) if mask>>x&1]
                for a,b in itertools.product(range(n),repeat=2):
                    edges = set(pairs+[(a,b)])
                    consistent = len({x for x,y in edges}) == len({y for x,y in edges}) == len(edges)
                    assert consistent == any(all(q[x] == y for x,y in edges) for q in ps)
                    count += 1
    states = [list(zip(p,o)) for p in itertools.permutations(range(2)) for o in itertools.product(range(3),repeat=2)]
    digest = hashlib.sha256(); cases = face_failures = 0
    for first in states:
        for second in states:
            for a,b in itertools.product(range(3),repeat=2):
                x,y = flat(first),flat(second)
                outa,outb = [forward(x,a)],[forward(y,b)]
                rename = dict(zip(x,y))
                for word in itertools.product(range(5),repeat=2):
                    u,v = x[:],y[:]
                    wa,wb = [forward(u,k) for k in word],[forward(v,k) for k in word]
                    assert [rename[z] for z in wa] == wb
                    assert rename[outa[0]]//3 == outb[0]//3
                    face_failures += rename[outa[0]] != outb[0]
                    record = [value for state in (first,second) for pair in state for value in pair]+[a,b]+list(word)+outa+outb+wa+wb
                    digest.update(bytes(record)); cases += 1
    assert count == r['preflight']['partial_extension_oracles'] == 6608
    assert cases == r['preflight']['physical_word_cases'] == 72900
    assert face_failures == r['preflight']['raw_face_entry_failures'] == 48600
    assert digest.hexdigest() == r['preflight']['physical_receipt_sha256']
    sources = json.loads((ROOT/'experiments/cyclic_pivot_cuts/sources.json').read_text())
    old = json.loads((ROOT/'experiments/cyclic_pivot_cuts/result.json').read_text())
    for source,phase,record in zip(sources,old['controls'],r['controls'],strict=True):
        assert check(source['panels'],source['blocks'],record['truth']) == 0
        check(source['panels'],phase['trace'][-1]['fit']['blocks'],record['fitted'])
    panels = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,panels.values())) == 1036
    key = old['actual']['trace'][-1]['fit']
    assert key['witness_sha256'] == r['frozen_key_sha256']
    conflicts = check(panels,key['blocks'],r['actual'])
    out = {'status':'PASS','partial_extension_oracles':count,'physical_word_cases':cases,
           'raw_face_false_exclusions_avoided':face_failures,'actual_entry_conflicts':conflicts,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
