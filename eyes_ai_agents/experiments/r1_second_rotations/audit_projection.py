"""Independently replay recorded witnesses and test label symmetry."""
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import struct
import sys

from run_projection import FIRST, SHIFTS, census, grouped, target_inputs, tiny_tests
from search import solve

HERE = Path(__file__).resolve().parent


def direct_two(row, deck, steps):
    positions = [deck.index(c) for c in range(83)]
    prev = None
    offset = word_start = 0
    found = []
    for i, card in enumerate(row):
        relative = (positions[card]-offset) % 83
        if relative < 4:
            width = i-word_start
            expected = (offset + width % 4) % 83
            phase = (width + int(deck[expected] == prev)) % 4
            assert relative == phase
            found.append(i)
            if len(found) == 2:
                break
            offset += steps[width % 2]
            word_start = i+1
        prev = card
    return found


def main():
    blob = (HERE / 'result.json').read_bytes()
    result = json.loads(blob)
    corpus, inputs = target_inputs()
    assert result['corpus_sha256'] == corpus
    assert result['input_tables'] == {label: sha for label, _, _, sha in inputs}
    assert result['tiny'] == tiny_tests()
    pairs = list(product(SHIFTS, repeat=2))
    summaries = {}
    rename = Random(1220099).sample(range(83), 83)
    for label, rows, histories, _ in inputs:
        catalog = grouped(struct.iter_unpack('<13h',
                          gzip.decompress((FIRST / f'{label}.i16.gz').read_bytes())))
        assert set(catalog) == set(histories)
        cases = [case for case in result['cases'] if case['label'] == label]
        assert [tuple(case['steps']) for case in cases] == pairs
        union = set()
        nfits = 0
        for case in cases:
            assert case['counts']['CAP'] == case['counts']['UNRUN'] == 0
            assert {tuple(rec['history']) for rec in case['histories']} == set(catalog)
            supported = set()
            for rec in case['histories']:
                key = tuple(rec['history'])
                if rec['status'] == 'NO':
                    continue
                assert rec['status'] == 'FIT'
                deck = rec['deck']
                assert sorted(deck) == list(range(83))
                assert tuple(sorted(deck[:4])) in catalog[key]
                for panel, row in enumerate(rows):
                    path = direct_two(row, deck, case['steps'])
                    assert (path[0] if path else len(row)) == key[panel]
                    if str(panel) in rec['second']:
                        assert (path[1] if len(path) == 2 else len(row)) == rec['second'][str(panel)]
                supported.add(key)
            assert len(supported) == case['counts']['FIT']
            assert len(catalog)-len(supported) == case['counts']['NO']
            union.update(supported)
            nfits += len(supported)
            if tuple(case['steps']) in [(-1, -1), (2, -2)]:
                relabelled = [[rename[c] for c in row] for row in rows]
                altered = {key: [tuple(sorted(rename[c] for c in q)) for q in quartets]
                           for key, quartets in catalog.items()}
                other = census(label, case['steps'], relabelled, altered)
                assert other['counts'] == case['counts'] and other['nodes'] == case['nodes']
                assert supported == {tuple(rec['history']) for rec in other['histories']
                                     if rec['status'] == 'FIT'}
        summaries[label] = dict(histories=len(histories), fit_pairs=nfits,
                                no_pairs=16*len(histories)-nfits,
                                fit_union=len(union),
                                removed_across_grid=len(histories)-len(union),
                                fitted_max_shortest=max(map(min, union)),
                                worst_fit=min(c['counts']['FIT'] for c in cases),
                                best_fit=max(c['counts']['FIT'] for c in cases))
    for control in result['controls']:
        fixture = control['fixture']
        for row, paths in zip(fixture['rows'], fixture['paths']):
            assert direct_two(row, fixture['root'], fixture['steps']) == paths[:2]
    output = dict(projection_sha256=sha256(blob).hexdigest(), summaries=summaries,
                  tiny=result['tiny'], relabel_cases=4,
                  control_deck_sha256=[sha256(bytes(c['fixture']['root'])).hexdigest()
                                       for c in result['controls']])
    if '--full' in sys.argv:
        full_blob = (HERE / 'full_recheck.json').read_bytes()
        full = json.loads(full_blob)
        assert full['projection_sha256'] == output['projection_sha256']
        prior_file = HERE.parent / 'r1_separator_rotations' / 'result.json'
        prior_blob = prior_file.read_bytes()
        assert full['prior_sha256'] == sha256(prior_blob).hexdigest()
        assert len(full['targets']) == 25
        assert {(x['label'], tuple(x['steps'])) for x in full['targets']} == {
            (x['label'], tuple(x['steps'])) for x in json.loads(prior_blob)['targets']
            if x['status'] == 'UNKNOWN'
        }
        by_step = {(x['label'], tuple(x['steps'])): x for x in result['cases']}
        rows_by_label = {label: rows for label, rows, _, _ in inputs}
        for trial in full['targets']:
            key = trial['label'], tuple(trial['steps'])
            assert trial['history_count'] == by_step[key]['counts']['FIT']
            if trial['status'] == 'EXHAUSTED':
                histories = [tuple(r['history']) for r in by_step[key]['histories']
                             if r['status'] == 'FIT']
                replay = solve(rows_by_label[key[0]], key[1], first_histories=histories,
                               seconds=120)
                assert replay['status'] == 'EXHAUSTED' and replay['nodes'] == trial['nodes']
        output['full_control_recovery'] = [
            dict(seed=p['fixture']['seed'], exact_deck=p['fixture']['root'] == witness['deck'],
                 exact_schedule=p['fixture']['paths'] == witness['separators'])
            for p, witness in zip(result['controls'], full['controls'])
        ]
        output['full_sha256'] = sha256(full_blob).hexdigest()
        output['full_counts'] = {s: sum(t['status'] == s for t in full['targets'])
                                 for s in ('EXHAUSTED', 'UNKNOWN', 'FIT')}
        output['additional_exhausted'] = [(x['label'], x['steps']) for x in full['targets']
                                          if x['status'] == 'EXHAUSTED']
    (HERE / 'audit.json').write_text(json.dumps(output, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
