import hashlib
import json
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bfs_closure(seed_pairs, maps):
    # Independent graph-component BFS equivariance closure
    adj = {i: set() for i in range(83)}
    for a, b in seed_pairs:
        adj[a].add(b)
        adj[b].add(a)

    def get_comps():
        cid = {}
        comps = []
        for i in range(83):
            if i in cid:
                continue
            q = deque([i])
            cid[i] = len(comps)
            comp = [i]
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if v not in cid:
                        cid[v] = cid[i]
                        comp.append(v)
                        q.append(v)
            comps.append(sorted(comp))
        return cid, comps

    while True:
        cid, comps = get_comps()
        added = False
        for m in maps:
            im = {v: k for k, v in m.items()}
            for mp in (m, im):
                for comp in comps:
                    imgs = [mp[x] for x in comp if x in mp]
                    for y in imgs[1:]:
                        if y not in adj[imgs[0]]:
                            adj[imgs[0]].add(y)
                            adj[y].add(imgs[0])
                            added = True
        if not added:
            return comps


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    corpus_path = ROOT / 'data/corpus.json'
    ctrls_path = ROOT / 'experiments/short_lag_resync_audit/controls.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']

    for key, path in [
        ('corpus', corpus_path),
        ('n770_controls', ctrls_path),
        ('plan', HERE / 'PLAN.md'),
        ('run', HERE / 'run.py'),
    ]:
        assert res['hashes'][key] == sha(path), f'hash mismatch {key}'

    rb_pairs = [(corpus['E1'][t], corpus['W1'][t]) for t in list(range(25, 29)) + list(range(33, 37))]
    rb_pairs += [(corpus['E4'][t], corpus['E5'][t]) for t in list(range(21, 25)) + [28] + list(range(32, 38)) if corpus['E4'][t] != corpus['E5'][t]]

    m_h5 = dict(zip(corpus['W1'][29:57], corpus['E2'][34:62]))
    m_h5_e1 = dict(zip(corpus['E1'][29:50], corpus['E2'][34:55]))
    m_h1 = dict(zip(corpus['E2'][39:71], corpus['E2'][74:106]))
    m_h3 = dict(zip(corpus['E4'][68:102], corpus['W4'][71:105]))

    shared_z = sorted(set(corpus['W1'][29:50]) & set(corpus['E1'][29:50]))
    cross_e2 = [(m_h5[z], m_h5_e1[z]) for z in shared_z if m_h5[z] != m_h5_e1[z]]

    cases = {
        'RB_only': (rb_pairs, []),
        'RB_plus_H5_H5E1': (rb_pairs + cross_e2, [m_h5, m_h5_e1]),
        'RB_plus_H5_H5E1_H1': (rb_pairs + cross_e2, [m_h5, m_h5_e1, m_h1]),
        'RB_plus_all_H5_H5E1_H1_H3': (rb_pairs + cross_e2, [m_h5, m_h5_e1, m_h1, m_h3]),
        'H5_H5E1_H1_H3_no_RB': (cross_e2, [m_h5, m_h5_e1, m_h1, m_h3]),
    }
    for name, (sp, ms) in cases.items():
        comps = bfs_closure(sp, ms)
        sizes = sorted([len(c) for c in comps], reverse=True)
        assert len(comps) == res['closures'][name]['num_classes']
        assert sizes[0] == res['closures'][name]['largest_class']
        assert sizes[:10] == res['closures'][name]['top_10_sizes']

    # Check late spans directly
    for key, (pa, pb, st) in [
        ('E1_W1_after_50', ('E1', 'W1', 50)),
        ('E4_E5_after_43', ('E4', 'E5', 43)),
        ('E4_W4_after_21', ('E4', 'W4', 21)),
    ]:
        info = res['late_aligned_runs'][key]
        for s, e in info['spans']:
            assert s >= st and e - s == info['max_len']
            assert corpus[pa][s:e] == corpus[pb][s:e]

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'closures_num_classes': {k: v['num_classes'] for k, v in res['closures'].items()},
        'closures_largest_class': {k: v['largest_class'] for k, v in res['closures'].items()},
        'meaning': 'Independent BFS closure and late-alignment verification.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
