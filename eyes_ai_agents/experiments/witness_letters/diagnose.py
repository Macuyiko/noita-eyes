"""POST-evaluation support audit only; no scoring, fitting or candidate changes."""
import hashlib
import json
import math
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
SEED = 2026102834


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def counts(symbols):
    training = [s for name in NAMES for s in symbols[name][:2 * len(symbols[name]) // 3]]
    suffix = [s for name in NAMES for s in symbols[name][2 * len(symbols[name]) // 3:]]
    a, b = Counter(training), Counter(suffix)
    rows = [[s, a[s], b[s]] for s in range(26)]
    # Independent direct counting of the same support categories.
    assert rows == [[s, training.count(s), suffix.count(s)] for s in range(26)]
    absent = [s for s in range(26) if not a[s]]
    return {'split_counts': rows, 'absent_from_training': absent,
            'suffix_cells_with_untrained_selector': sum(b[s] for s in absent),
            'tied_unused_row_assignment_permutations': math.factorial(len(absent))}


def main():
    source = ROOT / 'results/witness_letters.json'
    audit = ROOT / 'results/witness_letters_audit.json'
    output = ROOT / 'results/witness_letters_diagnostic.json'
    assert not output.exists(), 'Preserve original post-evaluation support diagnostic'
    report = json.loads(source.read_text())
    assert json.loads(audit.read_text())['report_sha256'] == sha(source)
    assert report['target_admitted'] and report['run_status'] == 'finished;independent audit pending'
    symbols = report['decoded_selectors']
    assert digest(symbols) == report['selector_sha256']
    target = counts(symbols)
    controls = []
    for i, record in enumerate(report['controls']):
        rng = random.Random(SEED + 400 + i)
        mappings = {name: rng.sample(range(26), 26) for name in NAMES}
        changed = {name: [mappings[name][s] for s in symbols[name]] for name in NAMES}
        assert record['index'] == i and record['permutations_sha256'] == digest(mappings)
        assert record['selector_sha256'] == digest(changed)
        controls.append(dict(counts(changed), index=i, selector_sha256=digest(changed)))
    result = {'schema': 'eyes-witness-letters-post-support-v1', 'report_sha256': sha(source),
              'audit_sha256': sha(audit), 'diagnostic_sha256': sha(Path(__file__)), 'target': target, 'controls': controls,
              'boundary': 'Post-evaluation support diagnosis, not a new fit, score, selection, gate repair or cipher exclusion.',
              'limitation': 'Controls preserve all within-panel equality patterns, but NOT global prefix/suffix row support; rank is not matched for this covariate.'}
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('Target unseen selector rows:', target['absent_from_training'],
          '; affected suffix cells:', target['suffix_cells_with_untrained_selector'])
    print('Control unseen-row counts:', [len(e['absent_from_training']) for e in controls])
    print('Diagnostic SHA256:', sha(output))


if __name__ == '__main__':
    main()
