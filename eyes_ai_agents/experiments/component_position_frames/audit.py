import hashlib
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def move(state,selector,n):
    slot = selector+3
    value = state[slot]
    if slot < 3*n:
        begin = slot-slot%3
        chosen = state[begin:begin+3]
        pivot = state[:3]
        state[:3],state[begin:begin+3] = chosen[1:]+chosen[:1],pivot
    return value


def physical(rows,key,inputs):
    chart = key['chart']; assert sorted(chart) == list(range(83))
    inverse = {x:i for i,x in enumerate(chart)}
    cells = 0
    for name,row in rows.items():
        initial = [3*c+(o+f)%3 for c,o in key['initials'][name] for f in range(3)]+[81,82]
        assert sorted(initial) == list(range(83))
        state = initial[:]; output = []
        for selector in inputs[name]:
            output.append(chart[move(state,selector,27)])
        assert output == row[1:]
        # Independent decryption by locating the full visible face, not just
        # finding a card tuple and calculating its face offset.
        state = initial[:]; decoded = []
        for raw in row[1:]:
            slot = state.index(inverse[raw]); assert slot >= 3
            selector = slot-3; decoded.append(selector)
            assert chart[move(state,selector,27)] == raw
        assert decoded == inputs[name]
        # Undo all position swaps/rotations to verify the physical inverse.
        for selector in reversed(decoded):
            if selector >= 78:
                continue
            begin = 3*(1+selector//3)
            packet,pivot = state[:3],state[begin:begin+3]
            state[:3],state[begin:begin+3] = pivot,packet[-1:]+packet[:-1]
        assert state == initial
        cells += len(decoded)
    assert cells == 1027
    for a,s,e,b,t in WINDOWS:
        assert inputs[a][s-1:e-1] == inputs[b][t-1:t+e-s-1]


def equivariance():
    cases = 0
    for n in range(2,7):
        # Distinct symbolic face packets; rotation phase attached to each card.
        state = [3*c+(c+f)%3 for c in range(n) for f in range(3)]+[3*n,3*n+1]
        for permutation in itertools.permutations(range(1,n)):
            mapping = [0,*permutation]
            def frame(a):
                result = a[:]
                for old,new in enumerate(mapping):
                    result[3*new:3*new+3] = a[3*old:3*old+3]
                return result
            for selector in range(3*(n-1)+2):
                renamed = selector if selector >= 3*(n-1) else 3*(mapping[1+selector//3]-1)+selector%3
                first,second = state[:],frame(state)
                assert move(first,selector,n) == move(second,renamed,n)
                assert frame(first) == second
                cases += 1
    return cases


def main():
    r = json.loads((HERE/'result.json').read_text())
    for path,digest in r['hashes'].items():
        assert sha(ROOT/path) == digest
    original = json.loads((ROOT/'experiments/physical_construction/construction_preflight.json').read_text())[2]
    rows = json.loads((ROOT/'experiments/physical_construction/sources.json').read_text())[0]['panels']
    assert r['old_key'] == original['key'] and r['old_selectors'] == original['selectors']
    assert canonical(r['old_key']) == r['old_key_sha256']
    assert canonical(r['new_key']) == r['new_key_sha256']
    expected = json.loads(json.dumps(r['old_key']))
    expected['initials']['E2'][1],expected['initials']['E2'][2] = expected['initials']['E2'][2],expected['initials']['E2'][1]
    assert expected == r['new_key']
    physical(rows,r['old_key'],r['old_selectors'])
    physical(rows,r['new_key'],r['new_selectors'])
    for name,word in r['old_selectors'].items():
        if name == 'E2':
            predicted = [s+3 if s<3 else s-3 if s<6 else s for s in word]
        else:
            predicted = word
        assert r['new_selectors'][name] == predicted
    obstruction = r['obstruction']; assert obstruction is not None
    a,p = obstruction['coordinates'][0]; b,q = obstruction['coordinates'][1]
    before = [r['old_selectors'][a][p-1],r['old_selectors'][b][q-1]]
    after = [r['new_selectors'][a][p-1],r['new_selectors'][b][q-1]]
    assert before == obstruction['old_selectors'] and after == obstruction['new_selectors']
    assert before[0] == before[1] and after[0] != after[1]
    assert sorted(r['components']) == sorted([['E1','W1'],['E2'],['E3'],['E4','E5','W4'],['W2'],['W3']])
    assert r['position_frame_classes_mod_common_frame'] == str(math.factorial(26)**5)
    assert abs(r['frame_classes_log2']-5*sum(math.log2(k) for k in range(1,27))) < 1e-10
    out = {'status':'PASS','physical_body_cells':2054,'equal_word_checks':8,
           'one_step_frame_equivariance_cases':equivariance(),'obstruction':obstruction,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
