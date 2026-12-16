"""Independent read-only checker: reconstruct source edges, then sum the proof."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WINDOWS = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33),
           ('E4', 68, 'W4', 71, 34)]


def verify(certificate, corpus, training):
    coefficients = [0] * 86
    for term in certificate['terms']:
        relation, offset = term['relation'], term['offset']
        if not 0 <= relation < len(WINDOWS):
            raise ValueError('bad relation')
        left, start, right, other, length = WINDOWS[relation]
        cap = 2 * length // 3 if training else length
        if not 0 <= offset < cap or not 0 < term['coefficient'] < 83:
            raise ValueError('bad source offset or coefficient')
        a, b = corpus[left][start + offset], corpus[right][other + offset]
        if (a, b) != (term['left'], term['right']):
            raise ValueError('edge does not occur at the claimed source coordinates')
        weight = term['coefficient']
        coefficients[a] -= weight
        coefficients[b] += weight
        coefficients[83 + relation] -= weight
    a, b = certificate['forced_equal_labels']
    if not 0 <= a < b < 83:
        raise ValueError('labels are not distinct')
    expected = [0] * 86
    expected[a], expected[b] = 1, -1
    if [v % 83 for v in coefficients] != [v % 83 for v in expected]:
        raise ValueError('linear combination does not prove the claimed collision')


def main():
    report = json.loads((ROOT / 'results/cyclic_relabeling.json').read_text())
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert [len(corpus[name]) for name in ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')] == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    assert sum(map(len, corpus.values())) == 1036
    assert report['windows'] == [list(window) for window in WINDOWS]
    for relative, expected in report['hashes'].items():
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == expected, relative
    for label, training in (('training', True), ('full_window_diagnostic', False)):
        result = report['real'][label]
        assert result['status'] == 'EXCLUDED'
        certificate = result['certificate']
        encoded = json.dumps(certificate, sort_keys=True, separators=(',', ':')).encode()
        assert hashlib.sha256(encoded).hexdigest() == result['certificate_sha256']
        verify(certificate, corpus, training)
        damaged = copy.deepcopy(certificate)
        damaged['terms'][0]['coefficient'] = damaged['terms'][0]['coefficient'] % 82 + 1
        try:
            verify(damaged, corpus, training)
        except ValueError:
            pass
        else:
            raise AssertionError('tampered coefficient accepted')
        print('PASS:', label, 'source-grounded exact certificate; coefficient tamper rejected')


if __name__ == '__main__':
    main()
