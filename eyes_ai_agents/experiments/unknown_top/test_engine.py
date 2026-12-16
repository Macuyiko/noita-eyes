"""N42 fixed all-top/oracle/codec/admission/budget preflight."""
import base64
import copy
import json
import random
from pathlib import Path

import engine
import check
from inputs import ROOT, SEED, encode, digest, sha

HERE = Path(__file__).resolve().parent


def tiny_inputs():
    rng, output = random.Random(SEED + 20000), []
    for i in range(64):
        if i < 32:
            initial = rng.sample(range(5), 5)
            active = rng.sample(range(1, 5), 2)
            selectors = {str(j): [rng.choice(active) for _ in range(12)] for j in range(3)}
            raw = {name: encode(row, initial) for name, row in selectors.items()}
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        output.append(raw)
    return output


def negatives():
    rng = random.Random(SEED + 26000)
    raw = {}
    for j in range(3):
        row = [rng.randrange(1, 5)]
        for _ in range(23):
            row.append(rng.choice([c for c in range(5) if c != row[-1]]))
        raw[str(j)] = row
    anchor = engine.admission(raw, 0, 5, 2)
    assert anchor['status'] == 'REJECTED_TOP_ANCHOR_BOUND'
    assert anchor == check.admission(raw, 0, 5, 2)
    zero_raw = {'0': [0, 1, 2]}
    zero = engine.admission(zero_raw, 0, 5, 2)
    assert zero['status'] == 'REJECTED_TOP_ZERO' and zero == check.admission(zero_raw, 0, 5, 2)
    return {'anchor_raw': raw, 'anchor_rejection': anchor, 'zero_raw': zero_raw, 'zero_rejection': zero}


def gates():
    data = tiny_inputs()
    assert data == check.tiny_inputs()
    tiny, misses, codec = [], [], []
    for i, raw in enumerate(data):
        wrapper = engine.fit(raw, SEED + 21000 + i, 5, 2, 3, 7, None)
        check.replay(raw, wrapper)
        expected = check.oracle(raw)
        zero_tops = [b['top'] for b in expected if b['minimum'] == 0]
        passed = not zero_tops or (wrapper['selected'] is not None and wrapper['selected']['error'] == 0)
        if not passed:
            misses.append(i)
        tiny.append({'index': i, 'raw_sha256': digest(raw), 'oracle': expected,
                     'zero_recovery_passed': passed, 'wrapper': wrapper})
        for branch in wrapper['branches']:
            if branch['status'] == 'FITTED' and len(codec) < 8:
                trace = branch['trace']
                decoded = check.unpack(trace)
                assert engine.pack(decoded) == trace
                bad_byte = copy.deepcopy(trace)
                compressed = bytearray(base64.b64decode(bad_byte['data']))
                compressed[len(compressed) // 2] ^= 1
                bad_byte['data'] = base64.b64encode(compressed).decode()
                bad_digest = copy.deepcopy(trace)
                bad_digest['json_sha256'] = '0' * 64
                for bad in (bad_byte, bad_digest):
                    try:
                        check.unpack(bad)
                    except (AssertionError, ValueError):
                        pass
                    else:
                        raise AssertionError('corrupted trace accepted')
                codec.append({'json_sha256': trace['json_sha256'], 'compressed_sha256': trace['compressed_sha256']})
    assert len(codec) == 8
    budget = engine.fit(data[0], SEED + 24000, 5, 2, 3, 7, None)
    assert check.replay(data[0], budget) == 21 * sum(b['status'] == 'FITTED' for b in budget['branches'])
    deadline = engine.fit(data[0], SEED + 24000, 5, 2, 3, 7, 0)
    assert check.replay(data[0], deadline) == 0 and deadline['status'] == 'UNKNOWN_SAFETY_LIMIT'
    renaming = check.renaming_gate(data[0])
    for i in range(16):
        rename = random.Random(SEED + 25000 + i).sample(range(5), 5)
        raw = {name: [rename[c] for c in row] for name, row in data[0].items()}
        for H in range(5):
            assert engine.admission(raw, H, 5, 2) == check.admission(raw, H, 5, 2)
    return {'tiny': tiny, 'oracle_zero_misses': misses, 'negatives': negatives(),
            'codec': {'roundtrips': 8, 'corruption_negatives': 16, 'records': codec},
            'budget': budget, 'deadline': deadline, 'renamings': renaming,
            'capability_gate_passed': not misses}


def main():
    path = ROOT / 'results/unknown_top_preflight.json'
    assert not path.exists(), 'Preserve original N42 preflight'
    result = gates()
    paths = list(HERE.glob('*.py')) + [HERE / 'PROTOCOL.md']
    paths += [ROOT / 'experiments/reserve_assignment' / name for name in ('engine.py', 'inputs.py', 'check.py')]
    report = {'schema': 'eyes-unknown-top-preflight-v1', 'seed': SEED, 'gates': result,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths}}
    check.audit_preflight(report)
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('N42preflight capability:', result['capability_gate_passed'], 'oracle-zero misses:', result['oracle_zero_misses'])
    print('Preflight SHA256:', sha(path))


if __name__ == '__main__':
    main()
