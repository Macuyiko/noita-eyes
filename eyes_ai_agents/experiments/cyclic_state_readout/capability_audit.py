"""Independent direct equation and transposition check of capability.json."""
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
receipt = json.loads((HERE/'capability.json').read_bytes())
old = json.loads((HERE/'alias_joint.json').read_bytes())
for name, expected in receipt['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected
rows = receipt['fixture_rows']
assert set(rows) == set('abcd') and {len(x) for x in rows.values()} == {21}
assert receipt['full_corpus_symbols'] == sum(map(len,
    json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values())) == 1036


def equations(key):
    q = key['wheel']
    assert sorted(q) == list(range(83)) and q[66] == 0
    for j in range(16):
        i = j+5
        delta = None
        for p in 'abcd':
            phase = key['phases'][p]
            d = (phase[i]-phase[i-1]) % 6
            if delta is None:
                delta = d
            assert delta == d
            assert (q[rows[p][i]]-key['centers'][j]) % 83 == (
                key['offsets'][key['classes'][phase[i]]])


def word_output(key, word):
    inverse = [None]*83
    for x, c in enumerate(key['wheel']):
        inverse[c] = x
    s, out = 0, []
    for j in word:
        phase = key['phases']['a']
        s = (s+phase[j+5]-phase[j+4]) % 6
        out.append(inverse[(key['centers'][j]+
                           key['offsets'][key['classes'][s]]) % 83])
    return out


swaps = 0
for name in ('known', 'blind'):
    key = old['controls'][name]
    equations(key)
    used = {66}
    for row in rows.values():
        used.update(row[5:21])
    free = sorted(set(range(83))-used)
    result = receipt['results'][name]
    assert free == result['free_labels'] and len(free) == 48
    assert str(math.factorial(48)) == result['free_permutations']
    for a, b in itertools.combinations(free, 2):
        q = key['wheel'][:]
        q[a], q[b] = q[b], q[a]
        equations(dict(key, wheel=q))
        swaps += 1
    other = receipt['alternative_keys'][name]
    equations(other)
    changes = [i for i in range(83) if key['wheel'][i] != other['wheel'][i]]
    assert sorted(changes) == sorted(result['swapped_labels'])
    assert word_output(key, result['word']) == result['original_outputs']
    assert word_output(other, result['word']) == result['changed_outputs']
    assert result['original_outputs'] != result['changed_outputs']

difference = receipt['generating_vs_blind']
for name, field in [('known', 'generating_outputs'), ('blind', 'blind_outputs')]:
    assert word_output(old['controls'][name], difference['word']) == difference[field]
assert difference['generating_outputs'] != difference['blind_outputs']
print(f'PASS: {swaps} free-label swaps, four frozen assignments, two predictive counterexamples')
