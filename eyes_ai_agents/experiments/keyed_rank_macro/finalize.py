"""Finalize interrupted N14 metadata only; never fit, resample or overwrite parent."""
import copy
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.language import MODES, build_model


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    source = ROOT / 'results/keyed_rank_macro.json'
    original = json.loads(source.read_text(encoding='utf-8'))
    assert original['run_status'] == 'running'
    for relative, expected in original['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert [len(original['modes'][m]['recovery']) for m in ('en_space', 'en_letters', 'fi_space')] == [2, 2, 1]
    assert 'fi_letters' not in original['modes']
    assert all(not item['passed'] for mode in original['modes'].values() for item in mode['recovery'])
    report = copy.deepcopy(original)
    unavailable = []
    for mode_index, mode in enumerate(MODES):
        model = build_model(mode)
        reserved_length = len(model['values']) - 8 * len(model['values']) // 10
        info = report['modes'].setdefault(mode, {'alphabet': model['alphabet'],
            'model_sha256': model['model_sha256'], 'recovery': [], 'admitted': False,
            'status': 'NO_FITS_INPUT_UNAVAILABLE'})
        for index in range(2):
            offset = 30000 + 3000 * index
            available = max(0, min(1036, reserved_length - offset))
            if index < len(info['recovery']):
                assert available == 1036
                continue
            assert available < 1036
            entry = {'seed': original['seed'] + 10000 * mode_index + 100 + index,
                     'resource_reserved_offset': offset, 'input_status': 'UNAVAILABLE_FROZEN_TEXT',
                     'available_characters': available, 'required_characters': 1036,
                     'reserved_characters': reserved_length, 'passed': None,
                     'gate_evaluated': False, 'fit_performed': False}
            info['recovery'].append(entry)
            unavailable.append({'mode': mode, 'plant': index, **entry})
        info['admitted'] = False
        info['gate_failure'] = 'Not admitted: evaluated gates failed and/or frozen calibration input unavailable.'
        assert 'real' not in info and 'controls' not in info
    assert len(unavailable) == 3
    # Exact fit entries, including all scores/keys/seeds, are retained unchanged.
    for mode, info in original['modes'].items():
        assert report['modes'][mode]['recovery'][:len(info['recovery'])] == info['recovery']
    report['run_status'] = 'FINALIZED_INCOMPLETE_FROZEN_INPUT_UNAVAILABLE'
    report['finalization'] = {'new_fits_performed': 0, 'completed_failed_gates': 5,
        'unevaluated_input_unavailable_cases': unavailable,
        'original_exception': 'ValueError: max() iterable argument is empty',
        'exception_site': 'experiments/keyed_rank/run.py: plant frequency allocation; insufficient frozen text',
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): sha(path) for path in (
            source, Path(__file__), HERE / 'FINALIZATION.md')}}
    output = ROOT / 'results/keyed_rank_macro_finalized.json'
    encoded = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    if output.exists():
        assert output.read_text(encoding='utf-8') == encoded, 'will not overwrite a differing finalization'
    else:
        output.write_text(encoded, encoding='utf-8')
    print('Preserved five failed fits; three frozen-input cases explicitly unavailable; zero new fits.')
    print('Parent SHA256:', sha(source))
    print('Finalized SHA256:', sha(output))


if __name__ == '__main__':
    main()
