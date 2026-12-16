"""N45 exact necessary-token-subset screen on target and unchanged controls."""
import json
from pathlib import Path

import engine
import check
from inputs import ROOT, NAMES, LENGTHS, prefix, raw_controls, sha, digest


def main():
    output = ROOT / 'results/token_union.json'
    assert not output.exists(), 'Preserve original N45 outcome'
    preflight_path = ROOT / 'results/token_union_preflight.json'
    preflight = json.loads(preflight_path.read_text())
    for relative, expected in preflight['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert preflight['gates']['capability_gate_passed'], 'Failed subset-positive gate forbids target search'
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    controls = raw_controls(corpus)
    report = {'schema': 'eyes-token-union-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'training_cells': 688, 'suffix_calculations': 0,
              'key_fits': 0, 'language_fits': 0, 'plaintext_equalities_used': 0,
              'hashes': {**check.code_hashes(), str(preflight_path.relative_to(ROOT)).replace('\\', '/'): sha(preflight_path)},
              'target': None, 'controls': [], 'tests': 0, 'run_status': 'running',
              'scope': 'Onlycommon83deck/nonzeroselector/cap26/swap-top+reserve82cycle+1/ordinaryfirstcells;notmeaning.'}
    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    save()
    report['target'] = engine.screen(prefix(corpus))
    report['tests'] += report['target']['tests']
    save()
    print('Target:', report['target']['status'], 'tests', report['target']['tests'], flush=True)
    for i, raw in enumerate(controls):
        screen = engine.screen(prefix(raw))
        report['controls'].append({'index': i, 'raw_sha256': digest(raw), 'prefix_sha256': digest(prefix(raw)), 'screen': screen})
        report['tests'] += screen['tests']
        save()
        print('Control', i, screen['status'], 'tests', screen['tests'], flush=True)
    assert report['tests'] <= 705500000
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', sha(output), flush=True)


if __name__ == '__main__':
    main()
