"""Verify receipts and replay each generating key using direct encryption."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from run import SHIFTS, digest, plant, target_inputs, tiny_check
from search import feasible_phases, fallback_length, separation_trace, solve

HERE = Path(__file__).resolve().parent


def check_control(control):
    for row, plain, expected_path in zip(control['rows'], control['plaintext'], control['paths']):
        deck = control['root'].copy()
        phase = 0
        found_path = []
        for index, rank in enumerate(plain):
            if rank == -1:
                pool = list(range(4))
            elif rank < 29:
                pool = [4+2*rank, 5+2*rank]
            else:
                start = 62+3*(rank-29)
                pool = [start, start+1, start+2]
            pos = pool[phase % len(pool)]
            if index and deck[pos] == row[index-1]:
                pos = pool[(phase+1) % len(pool)]
            assert deck[pos] == row[index]
            if rank == -1:
                found_path.append(index)
                offset = control['steps'][phase % 2]
                deck = [deck[(j+offset) % 83] for j in range(83)]
                phase = 0
            else:
                phase += 1
        assert found_path == expected_path


def check_residues(control):
    masks = {}
    for row, boundaries in zip(control['rows'], control['paths']):
        shift = start = 0
        for end in [*boundaries, len(row)]:
            skipped = fallback_length(row, start)
            for phase, card in enumerate(row[start:end]):
                if phase >= skipped:
                    key = shift, card
                    masks[key] = masks.get(key, 0) | (1 << (phase % 2)) | (4 << (phase % 3))
            shift = (shift+control['steps'][(end-start) % 2]) % 83
            start = end+1
    assert all(feasible_phases(mask) for mask in masks.values())


def main():
    blob = (HERE / 'result.json').read_bytes()
    result = json.loads(blob)
    corpus, inputs = target_inputs()
    assert corpus == result['corpus_sha256']
    assert result['solver_sha256'] == digest((HERE / 'search.py').read_bytes())
    assert result['runner_sha256'] == digest((HERE / 'run.py').read_bytes())
    assert result['first_table_sha256'] == {label: sha for label, _, _, sha in inputs}
    assert result['tiny'] == tiny_check()

    fingerprints = {}
    for control in result['controls']:
        assert sorted(control['root']) == list(range(83))
        check_control(control)
        check_residues(control)
        witness = control['search']
        assert witness['status'] == 'FIT'
        assert sorted(witness['deck']) == list(range(83))
        assert [separation_trace(r, witness['deck'], witness['steps'])[0]
                for r in control['rows']] == witness['separators']
        fingerprints[control['seed']] = {
            'generating_deck': digest(bytes(control['root'])),
            'relaxed_witness_deck': digest(bytes(witness['deck'])),
            'ciphertext': digest(json.dumps(control['rows']).encode()),
            'plaintext': digest(json.dumps(control['plaintext']).encode()),
            'exact_deck': control['root'] == witness['deck'],
            'exact_separators': control['paths'] == witness['separators'],
        }

    for index, steps in enumerate(product(SHIFTS, repeat=2)):
        for seed in range(8):
            extra = plant([70, 80, 90], steps, 1219100+8*index+seed)
            check_control(extra)
            check_residues(extra)

    counts = {}
    exhausted = {}
    for label, rows, histories, _ in inputs:
        cases = [c for c in result['targets'] if c['label'] == label]
        assert [tuple(c['steps']) for c in cases] == list(product(SHIFTS, repeat=2))
        counts[label] = {s: sum(c['status'] == s for c in cases)
                         for s in ('EXHAUSTED', 'UNKNOWN', 'FIT')}
        assert sum(counts[label].values()) == 16
        exhausted[label] = [c['steps'] for c in cases if c['status'] == 'EXHAUSTED']
        for case in cases:
            assert sum(case['farthest_panel_prefixes']) == case['farthest']
            assert all(0 <= p <= len(r) for p, r in zip(case['farthest_panel_prefixes'], rows))
            if case['status'] == 'EXHAUSTED':
                replay = solve(rows, case['steps'], first_histories=histories, seconds=120)
                assert replay['status'] == 'EXHAUSTED' and replay['nodes'] == case['nodes']
            if case['status'] == 'FIT':
                paths = [separation_trace(row, case['deck'], case['steps'])[0] for row in rows]
                assert paths == case['separators']
                assert tuple(p[0] if p else len(r) for p, r in zip(paths, rows)) in histories

    audit = dict(result_sha256=sha256(blob).hexdigest(), counts=counts,
                 exhausted=exhausted, planted_key_fingerprints=fingerprints,
                 extra_physical_residue_trials=128)
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
