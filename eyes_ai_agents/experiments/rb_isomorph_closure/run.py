import hashlib
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS_PATH = ROOT / 'data/corpus.json'
N770_CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
CORPUS_SHA = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close_equivariance(seed_pairs, maps):
    """Close equivalence relation R on 0..82 under u~v => m(u)~m(v) and m^-1(u)~m^-1(v)."""
    parent = list(range(83))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
            return True
        return False

    for a, b in seed_pairs:
        union(a, b)

    inv_maps = [{v: k for k, v in m.items()} for m in maps]
    changed = True
    rounds = 0
    while changed:
        changed = False
        rounds += 1
        for m, im in zip(maps, inv_maps, strict=True):
            # Forward propagation
            by_root = {}
            for x, y in m.items():
                r = find(x)
                if r in by_root:
                    if union(by_root[r], y):
                        changed = True
                else:
                    by_root[r] = y
            # Inverse propagation
            by_root_inv = {}
            for y, x in im.items():
                r = find(y)
                if r in by_root_inv:
                    if union(by_root_inv[r], x):
                        changed = True
                else:
                    by_root_inv[r] = x

    comps = {}
    for x in range(83):
        comps.setdefault(find(x), []).append(x)
    sizes = sorted([len(v) for v in comps.values()], reverse=True)
    return {
        'rounds': rounds,
        'num_classes': len(comps),
        'largest_class': sizes[0],
        'top_10_sizes': sizes[:10],
        'nontrivial_classes': sorted([sorted(v) for v in comps.values() if len(v) > 1], key=lambda v: (-len(v), v)),
    }


def max_aligned_run_after(a, b, start):
    best = 0
    best_spans = []
    cur = 0
    n = min(len(a), len(b))
    for i in range(start, n):
        if a[i] == b[i]:
            cur += 1
            if cur > best:
                best = cur
                best_spans = [[i - cur + 1, i + 1]]
            elif cur == best:
                best_spans.append([i - cur + 1, i + 1])
        else:
            cur = 0
    return best, best_spans


def main():
    t0 = time.monotonic()
    raw = CORPUS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA
    c = json.loads(raw)['full']
    n770_ctrls = json.loads(N770_CONTROLS_PATH.read_text(encoding='utf-8'))

    # Seed R-B pairs from N775
    rb_pairs = []
    for t in list(range(25, 29)) + list(range(33, 37)):
        rb_pairs.append((c['E1'][t], c['W1'][t]))
    for t in list(range(21, 25)) + [28] + list(range(32, 38)):
        if c['E4'][t] != c['E5'][t]:
            rb_pairs.append((c['E4'][t], c['E5'][t]))

    # Maps
    m_h5 = dict(zip(c['W1'][29:57], c['E2'][34:62]))
    m_h5_e1 = dict(zip(c['E1'][29:50], c['E2'][34:55]))
    m_h1 = dict(zip(c['E2'][39:71], c['E2'][74:106]))
    m_h3 = dict(zip(c['E4'][68:102], c['W4'][71:105]))

    # Also test cross-aligned W1[29:50) -> E2[34:55) vs E1[29:50) -> E2[34:55)
    # Note: m_h5 and m_h5_e1 already encode E2[38]=3 paired with both W1[33]=25 and E1[33]=40, etc.
    # Plus direct (m_h5(x), m_h5_e1(x)) on shared keys? Adding a virtual cross-link via (x,x) already handled by R-B pairs on differing positions!
    # Wait: what about shared keys like 26 where W1[34]=26->16 and E1[36]=26->19?
    # That is induced if we treat both W1[29:50) and E1[29:50) as mapping SAME slot/class to E2[34:55) => 16 ~ 19, etc.
    e2_bridge_pairs = []
    for t in range(29, 50):
        # E1[t] and W1[t] represent same plaintext at t -> m_h5_e1(E1[t]) and m_h5(W1[t]) are E2[t+5] (identical!),
        # AND for any label z in both W1[29:50) and E1[29:50), m_h5(z) and m_h5_e1(z) correspond to same class.
        pass
    # Wait: if W1[34]=26 and E1[36]=26 are the SAME homophone 26, then m_h5(26)=16 and m_h5_e1(26)=19 must be in the same class!
    # That IS automatically checked if we add (m_h5(z), m_h5_e1(z)) for z in intersection, OR via E2[39]=16 ~ E2[41]=19!
    shared_z = sorted(set(c['W1'][29:50]) & set(c['E1'][29:50]))
    cross_e2_pairs = [(m_h5[z], m_h5_e1[z]) for z in shared_z if m_h5[z] != m_h5_e1[z]]

    closures = {
        'RB_only': close_equivariance(rb_pairs, []),
        'RB_plus_H5_H5E1': close_equivariance(rb_pairs + cross_e2_pairs, [m_h5, m_h5_e1]),
        'RB_plus_H5_H5E1_H1': close_equivariance(rb_pairs + cross_e2_pairs, [m_h5, m_h5_e1, m_h1]),
        'RB_plus_all_H5_H5E1_H1_H3': close_equivariance(rb_pairs + cross_e2_pairs, [m_h5, m_h5_e1, m_h1, m_h3]),
        'H5_H5E1_H1_H3_no_RB': close_equivariance(cross_e2_pairs, [m_h5, m_h5_e1, m_h1, m_h3]),
    }

    # Horizon audit beyond pos 50 (E1/W1) and pos 43 (E4/E5) and [21:119) (E4/W4)
    e1_w1_late = max_aligned_run_after(c['E1'], c['W1'], 50)
    e4_e5_late = max_aligned_run_after(c['E4'], c['E5'], 43)
    e4_w4_late = max_aligned_run_after(c['E4'], c['W4'], 21)

    ctrl_e1_w1_late = [max_aligned_run_after(r['full']['E1'], r['full']['W1'], 50)[0] for r in n770_ctrls]
    ctrl_e4_e5_late = [max_aligned_run_after(r['full']['E4'], r['full']['E5'], 43)[0] for r in n770_ctrls]

    # Calibration checks: small 6-symbol partition preserved vs collapsed
    cal_ok = close_equivariance([(0, 1), (2, 3)], [{0: 2, 1: 3, 2: 0, 3: 1}])
    assert cal_ok['num_classes'] == 81 and cal_ok['largest_class'] == 2
    cal_bad = close_equivariance([(0, 1)], [{0: 1, 1: 2, 2: 3}])
    assert cal_bad['largest_class'] == 4

    result = {
        'schema': 'n776-rb-isomorph-closure-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'cross_e2_pairs_from_shared_W1_E1': [{'z': z, 'm_h5': m_h5[z], 'm_h5_e1': m_h5_e1[z]} for z in shared_z if m_h5[z] != m_h5_e1[z]],
        'closures': closures,
        'late_aligned_runs': {
            'E1_W1_after_50': {'max_len': e1_w1_late[0], 'spans': e1_w1_late[1], 'ctrl_max_range': [min(ctrl_e1_w1_late), max(ctrl_e1_w1_late)]},
            'E4_E5_after_43': {'max_len': e4_e5_late[0], 'spans': e4_e5_late[1], 'ctrl_max_range': [min(ctrl_e4_e5_late), max(ctrl_e4_e5_late)]},
            'E4_W4_after_21': {'max_len': e4_w4_late[0], 'spans': e4_w4_late[1]},
        },
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'corpus': sha(CORPUS_PATH),
            'n770_controls': sha(N770_CONTROLS_PATH),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'cross_e2_pairs': result['cross_e2_pairs_from_shared_W1_E1'],
        'closures_summary': {
            k: {f: v[f] for f in ('num_classes', 'largest_class', 'top_10_sizes', 'rounds')}
            for k, v in closures.items()
        },
        'late_aligned_runs': result['late_aligned_runs'],
        'seconds': result['seconds'],
    }, indent=2))


if __name__ == '__main__':
    main()
