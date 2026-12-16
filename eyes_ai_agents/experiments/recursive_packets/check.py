"""Independent actual-deck exhaustive key check; imports no experiment code."""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 2026102704


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def update(deck, rank):
    packets = []
    start, width = 0, rank + 1
    while start < len(deck):
        packets.append(deck[start:start + width])
        start += width
        width += 1
    result = []
    for packet in reversed(packets):
        result.extend(packet)
    return result


def direct_fit(corpus):
    failures, survivors = [], []
    locations = Counter()
    for a in range(1, 83):
        for b in range(83):
            rejected = False
            for panel, name in enumerate(NAMES):
                deck = [(a * position + b) % 83 for position in range(83)]
                for position, card in enumerate(corpus[name][:2 * len(corpus[name]) // 3]):
                    rank = deck.index(card)
                    if rank >= 42:
                        failures.append([a, b, panel, position, rank])
                        locations[(name, position)] += 1
                        rejected = True
                        break
                    deck = update(deck, rank)
                if rejected:
                    break
            if not rejected:
                survivors.append([a, b])
    assert len(failures) + len(survivors) == 6806
    return digest(failures), survivors, locations


def verify_fit(data, fitted):
    transcript, survivors, cells = direct_fit(data)
    assert transcript == fitted['ordered_rejection_transcript_sha256']
    assert survivors == fitted['training_survivors']
    assert sum(cells.values()) == fitted['rejected_keys']
    assert fitted['first_failure_coordinate_counts'] == [
        {'panel': name, 'position': position, 'keys': count}
        for (name, position), count in sorted(cells.items())]


def main():
    path = ROOT / 'results/recursive_packets.json'
    report = json.loads(path.read_text())
    assert report['gate_passed'] and report['rank_cap'] == 42
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS
    assert sum(map(len, corpus.values())) == 1036
    for rank in range(83):
        shuffled = update(list(range(83)), rank)
        assert sorted(shuffled) == list(range(83)) and shuffled[-1] == rank
    for index, fitted in enumerate(report['synthetic_recovery']):
        rng = random.Random(SEED + 100 + index)
        key = [rng.randrange(1, 83), rng.randrange(83)]
        assert key == fitted['key'] and digest(key) == fitted['key_sha256']
        while True:
            plain = {name: [rng.randrange(42) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
            synthetic = {}
            for name in NAMES:
                deck = [(key[0] * position + key[1]) % 83 for position in range(83)]
                cards = []
                for rank in plain[name]:
                    cards.append(deck[rank])
                    deck = update(deck, rank)
                synthetic[name] = cards
            if len({v for seq in synthetic.values() for v in seq}) == 83:
                break
        assert digest(synthetic) == fitted['synthetic_sha256']
        assert digest(plain) == fitted['plaintext_ranks_sha256']
        assert fitted['fit']['frozen_evaluation']['decoded_ranks'] == plain
        verify_fit(synthetic, fitted['fit'])
    print('PASS: independent exhaustive synthetic key recovery and exact source regeneration, 8/8')
    verify_fit(corpus, report['real'])
    assert not report['real']['training_survivors']
    assert report['real']['frozen_evaluation']['status'] == 'NOT_AVAILABLE'
    transformed = {name: [(7 * v + 13) % 83 for v in corpus[name]] for name in NAMES}
    verify_fit(transformed, report['affine_global_invariance'])
    for index, fitted in enumerate(report['global_permutation_controls']):
        mapping = random.Random(SEED + 400 + index).sample(range(83), 83)
        control = {name: [mapping[v] for v in corpus[name]] for name in NAMES}
        assert digest(control) == fitted['corpus_sha256']
        verify_fit(control, fitted)
    audit = {'schema': 'eyes-recursive-packet-independent-audit-v1',
             'result_sha256': file_hash(path), 'checker_sha256': file_hash(Path(__file__)),
             'synthetic_keys_recovered': 8, 'real_keys_exhaustively_rejected': 6806,
             'global_controls_independently_checked': 32, 'affine_invariance_checked': True,
             'scope': 'fixed packet recipe; ranks 0..41; affine initial deck; training prefixes only'}
    target = ROOT / 'results/recursive_packets_audit.json'
    target.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS: real exclusion, affine invariance and all 32 global controls independently checked')
    print('Audit:', target.relative_to(ROOT), 'sha256=' + file_hash(target))


if __name__ == '__main__':
    main()
