import hashlib
import json
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bfs_periodic(windows, d):
    """Independent BFS component check for periodic injective substitution."""
    adj = {}
    phases = {r: set() for r in range(d)}
    for w in windows:
        sa, sb = w['start_a'], w['start_b']
        for idx, (x, y) in enumerate(zip(w['left'], w['right'], strict=True)):
            u = ((sa + idx) % d, x)
            v = ((sb + idx) % d, y)
            phases[u[0]].add(u[1])
            phases[v[0]].add(v[1])
            adj.setdefault(u, []).append(v)
            adj.setdefault(v, []).append(u)
    comp_id = {}
    cid = 0
    for node in adj:
        if node in comp_id:
            continue
        q = deque([node])
        comp_id[node] = cid
        while q:
            cur = q.popleft()
            for nxt in adj[cur]:
                if nxt not in comp_id:
                    comp_id[nxt] = cid
                    q.append(nxt)
        cid += 1
    for r, syms in phases.items():
        seen_c = set()
        for s in syms:
            c = comp_id[(r, s)]
            if c in seen_c:
                return False
            seen_c.add(c)
    return True


def verify_group_proof(win_defs, step_list, start_x, expected_end):
    cur = start_x
    total_exp = 0
    for step in step_list:
        w = win_defs[step['window']]
        pos = step['rel_pos']
        lx, rx = w['left'][pos], w['right'][pos]
        assert lx == step['left'] and rx == step['right']
        if step.get('inv', False):
            assert cur == rx
            cur = lx
            total_exp -= w['delta']
        else:
            assert cur == lx
            cur = rx
            total_exp += w['delta']
    assert cur == expected_end
    return total_exp


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    corpus_path = ROOT / 'data/corpus.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']

    for k, p in [('corpus', corpus_path), ('plan', HERE / 'PLAN.md'), ('run', HERE / 'run.py')]:
        assert res['hashes'][k] == sha(p), f'hash mismatch {k}'

    win_defs = {
        'H1': {'name': 'H1', 'delta': 35, 'start_a': 39, 'start_b': 74, 'left': corpus['E2'][39:71], 'right': corpus['E2'][74:106]},
        'H2': {'name': 'H2', 'delta': 1, 'start_a': 57, 'start_b': 58, 'left': corpus['E4'][57:90], 'right': corpus['E5'][58:91]},
        'H3': {'name': 'H3', 'delta': 3, 'start_a': 68, 'start_b': 71, 'left': corpus['E4'][68:102], 'right': corpus['W4'][71:105]},
        'H5': {'name': 'H5', 'delta': 5, 'start_a': 29, 'start_b': 34, 'left': corpus['W1'][29:57], 'right': corpus['E2'][34:62]},
    }
    subsets = {
        'H3': ['H3'],
        'H5': ['H5'],
        'H1': ['H1'],
        'H3+H5': ['H3', 'H5'],
        'H1+H3': ['H1', 'H3'],
        'H1+H5': ['H1', 'H5'],
        'H1+H3+H5': ['H1', 'H3', 'H5'],
        'H1+H2+H3+H5': ['H1', 'H2', 'H3', 'H5'],
    }
    for label, names in subsets.items():
        ws = [win_defs[n] for n in names]
        surv = []
        for d in range(1, 138):
            if bfs_periodic(ws, d):
                surv.append(d)
        assert surv == res['periodic_d_1_to_137'][label]['surviving_d_1_to_137'], f'mismatch on {label}'

    # Independently verify group-clock conflict proofs against raw corpus coordinates
    for label in ('H3+H5', 'H1+H3+H5'):
        info = res['group_clock_arbitrary_set'][label]
        assert info['compatible'] is False
        d = info['detail']
        if d['type'] == 'composition_conflict':
            e1 = verify_group_proof(win_defs, d['proof1'], d['x'], d['z1'])
            e2 = verify_group_proof(win_defs, d['proof2'], d['x'], d['z2'])
            assert e1 == e2 == d['exp']
            assert d['z1'] != d['z2']
        elif d['type'] == 'injectivity_conflict':
            e1 = verify_group_proof(win_defs, d['proof1'], d['z'], d['x1'])
            e2 = verify_group_proof(win_defs, d['proof2'], d['x2'], d['z'])
            assert e1 == -d['exp'] and e2 == d['exp'] and d['x1'] != d['x2']
        else:
            raise AssertionError(f'unexpected conflict type {d["type"]}')

    # Negative check: damaged period detection
    assert not bfs_periodic([{'start_a': 0, 'start_b': 1, 'left': [0, 1], 'right': [1, 2]}], 1)

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'periodic_surviving_counts': {k: len(v['surviving_d_1_to_137']) for k, v in res['periodic_d_1_to_137'].items()},
        'group_clock_H3_H5_compatible': res['group_clock_arbitrary_set']['H3+H5']['compatible'],
        'group_clock_H1_H3_H5_compatible': res['group_clock_arbitrary_set']['H1+H3+H5']['compatible'],
        'meaning': 'Independent BFS period verification (d=1..137) and arbitrary-set group-clock conflict verification.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
