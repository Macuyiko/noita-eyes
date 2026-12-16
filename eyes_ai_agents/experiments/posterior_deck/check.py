"""Independent N57 literal-deck, Fraction posterior and retained-state auditor."""
import hashlib
import itertools
import json
import math
import random
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N57|2026102957|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def physical(row, initial):
    deck, codes = list(initial), []
    for c in row:
        k = deck.index(c)
        codes.append(k)
        deck.remove(c)
        deck = [c] + deck
    return codes


def raw_probability(row, initial, mapping, pi, A, B=None):
    codes = physical(row, initial)
    if 0 in codes:
        return F(0)
    text = [mapping[k] for k in codes]
    count = Counter(mapping[1:])
    probability = F(1)
    for t, l in enumerate(text):
        language = pi[l] if t == 0 else (B[text[t - 2]][text[t - 1]][l] if B is not None and t >= 2 else A[text[t - 1]][l])
        probability *= language / count[l]
    return probability


def posterior_law(row, mapping, pi, A):
    """Enumerate the proposed FFBS/new-rank/reverse-insertion sampling law."""
    n, a = len(mapping), len(pi)
    count = Counter(mapping[1:])
    recent, events, appeared = [], [], set()
    for c in row:
        r = recent.index(c) if c in recent else None
        events.append((c, len(recent), r))
        if r is not None:
            recent.pop(r)
        recent.insert(0, c)
        appeared.add(c)
    unnormalized = defaultdict(F)
    paths = 0
    for text in itertools.product(range(a), repeat=len(row)):
        base, choices = F(1), []
        for t, (c, s, r) in enumerate(events):
            letter = text[t]
            base *= pi[letter] if t == 0 else A[text[t - 1]][letter]
            if r is not None:
                base *= F(1, count[letter]) if r and mapping[r] == letter else 0
            else:
                choices.append([(c, k - s) for k in range(max(1, s), n) if mapping[k] == letter])
                base *= F(1, (n - s) * count[letter])
        if not base:
            continue
        for insertions in itertools.product(*choices):
            for tail in itertools.permutations(sorted(set(range(n)) - appeared)):
                deck = list(tail)
                for c, j in reversed(insertions):
                    deck.insert(j, c)
                unnormalized[tuple(deck)] += base / math.factorial(n - len(appeared))
                paths += 1
    z = sum(unnormalized.values(), F(0))
    return {q: value / z for q, value in unnormalized.items()}, z, paths


def tiny_suite():
    fixtures, total_pairs, total_paths, total_decks, wrong_ratio = [], 0, 0, 0, 0
    pi = [F(2, 5), F(3, 5)]
    A = [[F(3, 4), F(1, 4)], [F(1, 3), F(2, 3)]]
    B = []
    for first in range(2):
        rows = []
        for second in range(2):
            weights = [A[second][l] * ((3, 1) if first == 0 else (1, 2))[l] for l in range(2)]
            rows.append([v / sum(weights) for v in weights])
        B.append(rows)
    for i in range(32):
        n = 3 + i % 3
        rng = random.Random(seed('tiny', i))
        rows = []
        for _ in range(2):
            row = [rng.randrange(n)]
            for _ in range(2):
                row.append(rng.choice([c for c in range(n) if c != row[-1]]))
            rows.append(row)
        mapping = [-1] + [(r + i) % 2 for r in range(n - 1)]
        law, z, paths = posterior_law(rows[0], mapping, pi, A)
        decks = list(itertools.permutations(range(n)))
        anchor = {q: raw_probability(rows[0], q, mapping, pi, A) for q in decks}
        norm = sum(anchor.values(), F(0))
        assert z == norm / math.factorial(n)
        assert all(law.get(q, F(0)) == anchor[q] / norm for q in decks)
        target = {q: math.prod(raw_probability(row, q, mapping, pi, A, B) for row in rows) for q in decks}
        positive = [q for q in decks if target[q]]
        for left, right in itertools.product(positive, repeat=2):
            # T1 exact rational detailed balance, T2 square-root float check.
            for temperature in (1, 2):
                if temperature == 1:
                    ratio = target[right] / target[left] * anchor[left] / anchor[right]
                    forward = target[left] * law[right] * min(F(1), ratio)
                    backward = target[right] * law[left] * min(F(1), 1 / ratio)
                    assert forward == backward
                else:
                    ratio = (float(target[right] / target[left]) ** .5) * float(anchor[left] / anchor[right])
                    forward = float(target[left]) ** .5 * float(law[right]) * min(1, ratio)
                    backward = float(target[right]) ** .5 * float(law[left]) * min(1, 1 / ratio)
                    assert math.isclose(forward, backward, rel_tol=2e-14, abs_tol=1e-18)
                total_pairs += 1
            if anchor[left] != anchor[right]:
                bad = float(target[right] / target[left] * anchor[left] / anchor[right]) ** .5
                forward = float(target[left]) ** .5 * float(law[right]) * min(1, bad)
                backward = float(target[right]) ** .5 * float(law[left]) * min(1, 1 / bad)
                wrong_ratio += not math.isclose(forward, backward, rel_tol=1e-10, abs_tol=1e-20)
        fixtures.append({'index': i, 'n': n, 'raw': rows, 'F': mapping, 'normalizer': str(z),
                         'posterior_sha256': digest([[list(q), str(law.get(q, F(0)))] for q in decks]),
                         'positive_target_decks': len(positive), 'paths': paths})
        total_paths += paths
        total_decks += len(decks)
    assert wrong_ratio > 0
    return {'fixtures': fixtures, 'enumerated_decks': total_decks, 'posterior_paths': total_paths,
            'positive_pair_temperature_flows': total_pairs, 'wrong_tempered_correction_flow_failures': wrong_ratio}


def normalized(path):
    lines = Path(path).read_bytes().decode('utf-8-sig').splitlines()
    start = next(i for i, s in enumerate(lines) if s.startswith('*** START OF ') and s.rstrip().endswith('***'))
    end = next(i for i, s in enumerate(lines) if s.startswith('*** END OF ') and s.rstrip().endswith('***'))
    text = ''.join(c for c in unicodedata.normalize('NFC', '\n'.join(lines[start + 1:end])).lower() if 'a' <= c <= 'z')
    return [ord(c) - 97 for c in text]


def model():
    values = normalized(ROOT / 'experiments/homophonic_language/resources/en.txt')
    train = values[:7 * len(values) // 10]
    counts = Counter(train)
    p1 = np.array([(counts[l] + .5) / (len(train) + 13) for l in range(26)])
    probabilities = [p1]
    for order in (1, 2, 3):
        grams = Counter(tuple(train[t:t + order + 1]) for t in range(len(train) - order))
        context = Counter()
        for gram, count in grams.items():
            context[gram[:-1]] += count
        p = np.empty((26,) * (order + 1))
        for prefix in itertools.product(range(26), repeat=order):
            lower = probabilities[-1] if order == 1 else probabilities[-1][prefix[1:]]
            for l in range(26):
                p[prefix + (l,)] = (grams[prefix + (l,)] + 20 * lower[l]) / (context[prefix] + 20)
        probabilities.append(p)
    return probabilities


def validate_key(q, mapping, n=83, a=26):
    assert sorted(q) == list(range(n)) and len(mapping) == n and mapping[0] == -1
    assert set(mapping[1:]) == set(range(a))


def score(rows, q, mapping, probabilities, order=3):
    validate_key(q, mapping, len(q), len(probabilities[0]))
    count = Counter(mapping[1:])
    total, ranks, decoded = 0.0, [], []
    for row in rows:
        codes = physical(row, q)
        ranks.append(codes)
        if 0 in codes:
            return -math.inf, ranks, []
        text = [mapping[k] for k in codes]
        decoded.append(text)
        for t, l in enumerate(text):
            k = min(order, t)
            p = probabilities[k][tuple(text[t - k:t + 1])] if k else probabilities[0][l]
            total += math.log(float(p)) - math.log(count[l])
    return total, ranks, decoded


def collapsed(row, mapping, pi, A):
    n, a = len(mapping), len(pi)
    counts = Counter(mapping[1:])
    recent, alpha, logz = [], None, 0.0
    for c in row:
        emission = np.zeros(a)
        if c in recent:
            rank = recent.index(c)
            if rank:
                emission[mapping[rank]] = 1 / counts[mapping[rank]]
            recent.pop(rank)
        else:
            s = len(recent)
            for r in range(max(1, s), n):
                emission[mapping[r]] += 1 / (counts[mapping[r]] * (n - s))
        recent.insert(0, c)
        weights = (pi if alpha is None else alpha @ A) * emission
        scale = sum(weights)
        if scale == 0:
            return -math.inf
        alpha = weights / scale
        logz += math.log(scale)
    return logz


def regenerate(probabilities):
    source = normalized(ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt')
    counts = [1] * 26
    for _ in range(56):
        best = max(range(26), key=lambda l: probabilities[0][l] / (counts[l] + 1))
        counts[best] += 1
    def key(rng):
        q = rng.sample(range(83), 83)
        f = [l for l, count in enumerate(counts) for _ in range(count)]
        rng.shuffle(f)
        return q, [-1] + f
    def encrypt(plain, q, mapping, rng):
        rows, ranks = [], []
        for text in plain:
            positions = {c: k for k, c in enumerate(q)}
            row, codes = [], []
            for l in text:
                r = rng.choice([k for k in range(1, 83) if mapping[k] == l])
                c = next(c for c, k in positions.items() if k == r)
                for other in positions:
                    if positions[other] < r:
                        positions[other] += 1
                positions[c] = 0
                row.append(c)
                codes.append(r)
            rows.append(row)
            ranks.append(codes)
        return rows, ranks
    positives, controls = [], []
    for i in range(4):
        rng = random.Random(seed('plant', i))
        q, f = key(rng)
        plain, offset = [], None
        if i < 2:
            for n in LENGTHS:
                text = []
                for _ in range(n):
                    k = min(3, len(text))
                    p = probabilities[k][tuple(text[-k:])] if k else probabilities[0]
                    text.append(rng.choices(range(26), weights=p, k=1)[0])
                plain.append(text)
        else:
            offset = rng.randrange(len(source) - 1036 + 1)
            at = offset
            for n in LENGTHS:
                plain.append(source[at:at + n])
                at += n
        raw, ranks = encrypt(plain, q, f, rng)
        positives.append({'kind': 'positive', 'index': i, 'initial': q, 'F': f, 'plain': plain,
                          'raw': raw, 'ranks': ranks, 'source_offset': offset, 'key_sha256': digest({'Q': q, 'F': f})})
        rng = random.Random(seed('control', i))
        text = [row[:] for row in plain]
        for row in text:
            rng.shuffle(row)
        q, f = key(rng)
        raw, ranks = encrypt(text, q, f, rng)
        controls.append({'kind': 'control', 'index': i, 'initial': q, 'F': f, 'plain': text,
                         'raw': raw, 'ranks': ranks, 'source_offset': None, 'key_sha256': digest({'Q': q, 'F': f})})
    return positives + controls


def metrics(raw, truth, q, mapping, probabilities):
    full, codes, decoded = score(raw, q, mapping, probabilities)
    cut = [2 * len(row) // 3 for row in raw]
    train, _, _ = score([row[:c] for row, c in zip(raw, cut)], q, mapping, probabilities)
    right_train = sum(a == b for row, target, c in zip(decoded, truth, cut) for a, b in zip(row[:c], target[:c]))
    right_suffix = sum(a == b for row, target, c in zip(decoded, truth, cut) for a, b in zip(row[c:], target[c:]))
    return {'training_loglikelihood': train, 'full_loglikelihood': full, 'suffix_conditional_loglikelihood': full - train,
            'training_correct': right_train, 'suffix_correct': right_suffix,
            'training_accuracy': right_train / 688, 'suffix_accuracy': right_suffix / 348,
            'decoded': decoded, 'ranks_sha256': digest(codes)}


def main():
    result_path = ROOT / 'results/posterior_deck.json'
    result = json.loads(result_path.read_text(encoding='utf-8'))
    for name, expected in result['hashes'].items():
        assert sha(ROOT / name) == expected
    pre = json.loads((ROOT / 'results/posterior_deck_preflight.json').read_text())
    assert pre['status'] == 'PASS_PREFLIGHT' and tiny_suite() == pre['tiny']
    probabilities = model()
    model_hash = hashlib.sha256(b''.join(p.astype('<f8').tobytes() for p in probabilities)).hexdigest()
    assert model_hash == result['model_sha256']
    fixtures = regenerate(probabilities)
    assert fixtures == result['fixtures']
    assert len(result['datasets']) == 8
    selected_states = 0
    decisions = []
    for index, (fixture, dataset) in enumerate(zip(fixtures, result['datasets'])):
        assert dataset['dataset_index'] == index
        raw, truth = fixture['raw'], fixture['plain']
        assert list(map(len, raw)) == list(LENGTHS)
        assert all(physical(row, fixture['initial']) == code for row, code in zip(raw, fixture['ranks']))
        if index >= 4:
            assert all(Counter(a) == Counter(b) for a, b in zip(truth, fixtures[index - 4]['plain']))
        if dataset['status'] == 'UNKNOWN_TIMEOUT':
            assert dataset.get('selected') is None
            decisions.append(False)
            continue
        assert dataset['status'] == 'FINISHED' and len(dataset['restarts']) == 4
        assert dataset['elapsed_seconds'] <= 600
        best = None
        for j, restart in enumerate(dataset['restarts']):
            assert restart['seed'] == seed(f'fit-{index}', j) and restart['iterations'] == 20000
            for prefix, field in (('best', 'best_loglikelihood'), ('current', 'current_loglikelihood')):
                q, f = restart[prefix + '_Q'], restart[prefix + '_F']
                rows = [row[:2 * len(row) // 3] for row in raw]
                actual = score(rows, q, f, probabilities)[0]
                assert abs(actual - restart[field]) < 1e-7
                selected_states += 1
                assert restart[prefix + '_key_sha256'] == digest({'Q': q, 'F': f})
            counts = restart['counters']
            assert sum(c[0] for c in counts) == 20000 and all(0 <= c[2] <= c[1] <= c[0] for c in counts)
            assert 0 <= restart['posterior_failures'] <= counts[0][0] - counts[0][1]
            assert len(restart['trace']) == 20
            prevbest, prevaccept, prevpost = -math.inf, 0, 0
            for t, point in enumerate(restart['trace']):
                step, current, maximum, accepted, postaccepted = point
                assert step == (t + 1) * 1000 and current <= maximum + 1e-7
                assert maximum >= prevbest - 1e-7 and accepted >= prevaccept and postaccepted >= prevpost
                prevbest, prevaccept, prevpost = maximum, accepted, postaccepted
            assert abs(restart['trace'][-1][1] - restart['current_loglikelihood']) < 1e-7
            assert abs(restart['trace'][-1][2] - restart['best_loglikelihood']) < 1e-7
            assert restart['trace'][-1][3] == sum(c[2] for c in counts) and restart['trace'][-1][4] == counts[0][2]
            if best is None or restart['best_loglikelihood'] > best['best_loglikelihood']:
                best = restart
        assert dataset['selected']['Q'] == best['best_Q'] and dataset['selected']['F'] == best['best_F']
        actual = metrics(raw, truth, best['best_Q'], best['best_F'], probabilities)
        for field, value in actual.items():
            if isinstance(value, float):
                assert abs(value - dataset['evaluation'][field]) < 1e-7
            else:
                assert value == dataset['evaluation'][field]
        decision = actual['training_accuracy'] >= .9 and actual['suffix_accuracy'] >= .9
        assert dataset['recovery_gate'] == decision
        decisions.append(decision)
        print('Audited retained keys', index, 'train/suffix', actual['training_correct'], actual['suffix_correct'], flush=True)
    assert result['all_positive_gates_pass'] == all(decisions[:4])
    assert result['target_fits'] == result['target_likelihood_calls'] == 0
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert [len(corpus[name]) for name in NAMES] == list(LENGTHS) and result['analysis_corpus_cells'] == 1036
    audit_path = ROOT / 'results/posterior_deck_audit.json'
    assert not audit_path.exists()
    audit = {'status': 'PASS_SCOPED_AUDIT_NOT_SOLUTION', 'result_sha256': sha(result_path),
             'checker_sha256': sha(__file__), 'retained_states': selected_states,
             'tiny': {k: v for k, v in pre['tiny'].items() if k != 'fixtures'},
             'recovery_gates': decisions, 'all_positive_gates_pass': all(decisions[:4]),
             'full_rejected_proposals_replayed': False, 'target_fits': 0,
             'scope': 'Literal retained-deck/key/source/model/selection/counter/accuracy audit and exact tiny posterior/detailed balance. Not all full rejected proposals or global optimality.'}
    audit_path.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS independent scoped audit', sha(audit_path))


if __name__ == '__main__':
    main()
