import hashlib
import json
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_periodic_stat(corpus, windows, row):
    d = row['d']
    adj = {}
    phases = {r: set() for r in range(d)}
    for seq in corpus.values():
        for t, sym in enumerate(seq):
            phases[t % d].add(sym)
    for w in windows:
        sa, sb = w['start_a'], w['start_b']
        for idx, (x, y) in enumerate(zip(w['left'], w['right'], strict=True)):
            u = ((sa + idx) % d, x)
            v = ((sb + idx) % d, y)
            phases[u[0]].add(x)
            phases[v[0]].add(y)
            adj.setdefault(u, []).append(v)
            adj.setdefault(v, []).append(u)
    comp = {}
    cid = 0
    for r, syms in phases.items():
        for s in syms:
            node = (r, s)
            if node in comp:
                continue
            q = deque([node])
            comp[node] = cid
            while q:
                cur = q.popleft()
                for nxt in adj.get(cur, ()):
                    if nxt not in comp:
                        comp[nxt] = cid
                        q.append(nxt)
            cid += 1
    for r, syms in phases.items():
        seen = {comp[(r, s)] for s in syms}
        assert len(seen) == len(syms)
    assert row['total_phase_sym_pairs'] == sum(len(syms) for syms in phases.values())
    assert row['merged_roots_total'] == cid
    assert row['min_syms_in_a_phase'] == min(len(syms) for syms in phases.values())
    assert row['max_syms_in_a_phase'] == max(len(syms) for syms in phases.values())


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    corpus_path = ROOT / 'data/corpus.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']

    for key, path in [
        ('corpus', corpus_path),
        ('n771_helper', ROOT / 'experiments/epoch_resync_profile/run.py'),
        ('n772_helper', ROOT / 'experiments/periodic_and_group_clock_audit/run.py'),
        ('plan', HERE / 'PLAN.md'),
        ('run', HERE / 'run.py'),
    ]:
        assert res['hashes'][key] == sha(path), f'hash mismatch {key}'

    for kname, gdata in res['g3b_equivariant_deck'].items():
        assert len(gdata['samples']) == 16
        for row in gdata['samples']:
            assert row['lag1'] == 0, f'{kname} seed {row["seed"]} had adjacent double'

    win_defs = [
        {'start_a': 39, 'start_b': 74, 'left': corpus['E2'][39:71], 'right': corpus['E2'][74:106]},
        {'start_a': 68, 'start_b': 71, 'left': corpus['E4'][68:102], 'right': corpus['W4'][71:105]},
        {'start_a': 29, 'start_b': 34, 'left': corpus['W1'][29:57], 'right': corpus['E2'][34:62]},
    ]
    for row in res['periodic_surviving_stats_d_le_40']:
        verify_periodic_stat(corpus, win_defs, row)

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'periodic_checked_d': [r['d'] for r in res['periodic_surviving_stats_d_le_40']],
        'g3b_all_lag1_zero': True,
        'meaning': 'Independent verification of G3b bounded-cooldown deck statistics and periodic phase-symbol bounds.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
