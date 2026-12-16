"""N55 original finite preflight before full recovery fits."""
import json
import random
import sys
from pathlib import Path

import numba
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.linear_language_beam import check
from experiments.linear_language_beam import engine as e

HERE = Path(__file__).resolve().parent


def as_item(events, result, unigram, quad, width):
    status, depth, tested, forms, known, score, parents, letters, scores, widths, reasons = result
    return {'events': events.tolist(), 'status': int(status), 'depth': int(depth), 'tested': int(tested),
            'unigram': unigram.tolist(), 'quad': quad.tolist(), 'width': width,
            'parents': parents.tolist(), 'letters': letters.tolist(), 'scores': scores.tolist(),
            'widths': widths.tolist(), 'reasons': reasons.tolist()}


def main():
    output = ROOT / 'results/linear_language_beam_preflight.json'
    assert not output.exists(), 'Preserve original preflight'
    assert (np.__version__, numba.__version__) == ('2.5.4', '0.68.1')
    paths = []
    for i in range(128):
        rng = random.Random(e.seed('affine', i))
        raw = {'A': [rng.randrange(5) for _ in range(6)], 'B': [rng.randrange(5) for _ in range(6)]}
        events = e.schedule(raw)
        text = [rng.randrange(2) for _ in events]
        forms, known, hashes = e.initial(5, 2)
        updates = []
        for event, c in zip(events, text):
            reason = int(e.advance(forms, known, hashes, int(event[2]), int(event[3]), c, 5))
            updates.append({'reason': reason, 'forms': forms.tolist(), 'known': known.tolist()})
            if reason:
                break
        paths.append({'events': events.tolist(), 'letters': text, 'updates': updates})
    beams = []
    for i in range(32):
        rng = random.Random(e.seed('tiny-beam', i))
        raw = {'A': [rng.randrange(5) for _ in range(3)], 'B': [rng.randrange(5) for _ in range(3)]}
        events = e.schedule(raw)
        unigram = np.log(np.array([0.4, 0.6]))
        quad = np.log(np.array([0.3, 0.7] * 8))
        result = e.beam(events, 2, 5, unigram, quad, 16, 100000)
        beams.append(as_item(events, result, unigram, quad, 16))
    reasons = []
    for kind in (1, 2, 3, 4):
        f, k, h = e.initial(5, 2)
        if kind in (1, 2):
            f[5] = 0
            f[5, -1] = 2 if kind == 1 else 1
        elif kind == 4:
            f[2] = f[5]
            k[2] = 1
        for row in range(len(h)):
            h[row] = e.fingerprint(f[row])
        previous, current, letter = (0, 1, 0) if kind == 1 else ((0, 2, 0) if kind == 2 else ((0, 0, 0) if kind == 3 else (0, 2, 1)))
        reasons.append(int(e.advance(f, k, h, previous, current, letter, 5)))
    f, k, h = e.initial(5, 2)
    h[1] = e.fingerprint(f[5])  #deliberately equal hash, DIFFERENT actual affine rows
    hash_guard = int(e.advance(f, k, h, 0, 2, 0, 5)) == 0
    raw = {'A': [1, 3, 4], 'B': [2, 3, 0]}
    events = e.schedule(raw)
    unigram = np.log(np.array([0.4, 0.6]))
    quad = np.log(np.array([0.3, 0.7] * 8))
    baseline = e.beam(events, 2, 5, unigram, quad, 16, 100000)
    assert baseline[0] == 0
    codes = [int(e.beam(events, 2, 5, unigram, quad, 16, limit)[0]) for limit in (0, 1, baseline[2] - 1, baseline[2])]
    original = as_item(events, baseline, unigram, quad, 16)
    bad_names = []
    for name in ('parent', 'letter', 'score'):
        altered = json.loads(json.dumps(original))
        field = {'parent': 'parents', 'letter': 'letters', 'score': 'scores'}[name]
        altered[field][0][0] = 99
        try:
            check.verify_tiny_beam(altered)
        except AssertionError:
            bad_names.append(name)
        else:
            raise AssertionError('Corrupt trace accepted')
    changed = {name: row[:2] + [(row[2] + 1) % 5] for name, row in raw.items()}
    assert np.array_equal(e.schedule(raw), e.schedule(changed))
    invariant = True
    rng = random.Random(e.seed('rename', 0))
    for _ in range(16):
        perm = [0, 1] + rng.sample(range(2, 5), 3)
        renamed = {name: [perm[c] for c in row] for name, row in raw.items()}
        result = e.beam(e.schedule(renamed), 2, 5, unigram, quad, 16, 100000)
        invariant &= np.array_equal(result[6], baseline[6]) and np.array_equal(result[7], baseline[7])
    assert invariant
    report = {'schema': 'eyes-linear-language-beam-preflight-v1',
              'hashes': {p.relative_to(ROOT).as_posix(): e.sha(p) for p in (HERE / 'PROTOCOL.md', HERE / 'engine.py', HERE / 'check.py', Path(__file__), ROOT / 'experiments/source_linear/check.py')},
              'paths': paths, 'tiny_beams': beams, 'mechanical_reason_fixtures': reasons,
              'hash_collision_guard_passed': hash_guard, 'trace_corruptions_rejected': bad_names,
              'budget_codes': codes, 'suffix_input_invariance_passed': True, 'tiny_renaming_cases': 16,
              'full_fits': 0, 'target_fits': 0, 'preflight_gate_passed': True}
    checks = check.verify_preflight(report)
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    audit_path = ROOT / 'results/linear_language_beam_preflight_audit.json'
    assert not audit_path.exists()
    audit = {'schema': 'eyes-linear-language-beam-preflight-audit-v1', 'preflight_sha256': e.sha(output),
             'checker_sha256': e.sha(HERE / 'check.py'), 'checks': checks}
    audit_path.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N55 independent direct-equation/literal-beam/scalar preflight', checks)
    print('Preflight SHA256:', e.sha(output))
    print('Preflight audit SHA256:', e.sha(audit_path))


if __name__ == '__main__':
    main()
