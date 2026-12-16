"""Independent auditor for N1055 (does NOT import run.py)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'
RUN_PATH = EXP_DIR / 'run.py'
RESULT_PATH = EXP_DIR / 'result.json'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


def fsha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ind_deranged_map(a: list[int], b: list[int]) -> tuple[bool, dict[int, int]]:
    if len(a) != len(b):
        return False, {}
    f, g = {}, {}
    for x, y in zip(a, b):
        if x == y or f.get(x, y) != y or g.get(y, x) != x:
            return False, {}
        f[x] = y
        g[y] = x
    return True, f


def ind_pair_max_R(A: list[int], B: list[int], same: bool, skip_d3: bool = False) -> int:
    la, lb = len(A), len(B)
    best = 0
    d_lo = 1 if same else -(la - 2)
    d_hi = lb - 2
    for d in range(d_lo, d_hi + 1):
        if skip_d3 and d == 3:
            continue
        a0 = max(1, 1 - d)
        a1 = min(la, lb - d)
        pos_a, pos_b = {}, {}
        left = a0
        for right in range(a0, a1):
            va, vb = A[right], B[right + d]
            if va == vb:
                left = right + 1
                pos_a[va] = right
                pos_b[vb] = right
                continue
            p1 = pos_a.get(va, -1)
            if p1 >= left and B[p1 + d] != vb:
                left = p1 + 1
            p2 = pos_b.get(vb, -1)
            if p2 >= left and A[p2] != va:
                left = p2 + 1
            if same and right - left + 1 > d:
                left = right - d + 1
            pos_a[va] = right
            pos_b[vb] = right
            wlen = right - left + 1
            if wlen > best + 1:
                seen = len(set(A[left:right + 1]))
                r = wlen - seen
                if r > best:
                    best = r
    return best


def main() -> None:
    res = json.loads(RESULT_PATH.read_text(encoding='utf-8'))
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    controls = json.loads(CONTROLS_PATH.read_text(encoding='utf-8'))

    # 1. Hashes
    assert res['hashes']['corpus_json'] == fsha(CORPUS_PATH)
    assert res['hashes']['n770_controls_json'] == fsha(CONTROLS_PATH)
    assert res['hashes']['plan_md'] == fsha(PLAN_PATH)
    assert res['hashes']['run_py'] == fsha(RUN_PATH)

    # 2. Independently verify all 45 panel pairs max_R in actual_all
    pm = res['part_a_pair_matrix']['actual_all']['pair_max']
    for i in range(len(NAMES)):
        for j in range(i, len(NAMES)):
            pa, pb = NAMES[i], NAMES[j]
            ind_r = ind_pair_max_R(corpus[pa], corpus[pb], same=(i == j), skip_d3=False)
            assert ind_r == pm[f'{pa}_{pb}']['max_R'], f'Pair {pa}_{pb} mismatch: {ind_r} vs {pm[f"{pa}_{pb}"]["max_R"]}'

    # Verify every reported R>=4 window is a genuine deranged bijection with exact R
    for w in res['part_a_pair_matrix']['actual_all']['windows_ge4']:
        a = corpus[w['panel_a']][w['start_a']:w['start_a'] + w['L']]
        b = corpus[w['panel_b']][w['start_b']:w['start_b'] + w['L']]
        ok, mp = ind_deranged_map(a, b)
        assert ok and len(mp) == w['D'] and (w['L'] - len(mp)) == w['R'] and (w['start_b'] - w['start_a']) == w['shift']

    # Independently check group max_R across all 32 controls (spot-verify full cluster1/cluster2/middle/cross on all 32!)
    c1_set, c2_set, mid_set = {'E1', 'W1', 'E2'}, {'E4', 'W4', 'E5'}, {'W2', 'E3', 'W3'}
    g_ctrl = {'cluster1': [], 'cluster2': [], 'middle': [], 'cross_cluster': []}
    for c in controls:
        cf = c['full']
        gm = {'cluster1': 0, 'cluster2': 0, 'middle': 0, 'cross_cluster': 0}
        for i in range(len(NAMES)):
            for j in range(i, len(NAMES)):
                pa, pb = NAMES[i], NAMES[j]
                g = 'cluster1' if (pa in c1_set and pb in c1_set) else (
                    'cluster2' if (pa in c2_set and pb in c2_set) else (
                        'middle' if (pa in mid_set and pb in mid_set) else 'cross_cluster'
                    )
                )
                r = ind_pair_max_R(cf[pa], cf[pb], same=(i == j), skip_d3=(pa == 'E4' and pb == 'W4'))
                if r > gm[g]:
                    gm[g] = r
        for g in gm:
            g_ctrl[g].append(gm[g])
    for g in g_ctrl:
        rep = res['part_a_pair_matrix']['group_vs_32_controls'][g]
        assert [min(g_ctrl[g]), max(g_ctrl[g])] == rep['ctrl_max_R_range']

    # 3. Independently verify Cluster 2 late 3-way triangle E4[68:98) <-> W4[71:101) <-> E5[69:99)
    e4, w4, e5 = corpus['E4'], corpus['W4'], corpus['E5']
    ok1, f4w = ind_deranged_map(e4[68:98], w4[71:101])
    ok2, fw5 = ind_deranged_map(w4[71:101], e5[69:99])
    ok3, f45 = ind_deranged_map(e4[68:98], e5[69:99])
    assert ok1 and ok2 and ok3 and len(f4w) == 25
    assert all(fw5[f4w[e4[68 + k]]] == f45[e4[68 + k]] == e5[69 + k] for k in range(30))

    # Independently verify W4/E5 -1 vs -2 indel junction (0/9 agreeing shared edges!)
    ok_m1, fm1 = ind_deranged_map(w4[34:67], e5[33:66])
    ok_m2, fm2 = ind_deranged_map(w4[68:101], e5[66:99])
    assert ok_m1 and ok_m2
    shared = sorted(set(fm1) & set(fm2))
    agree = [k for k in shared if fm1[k] == fm2[k]]
    ij = res['part_b_cluster2_triangles']['W4_E5_indel_junction']
    assert len(shared) == ij['shared_domain_between_m1_and_m2'] == 9
    assert len(agree) == ij['agreeing_edges_between_m1_and_m2'] == 0

    # Independently verify E4[46:65) ~ W4[48:67) (shift +2, 19 cells ending right before W4[67]!)
    ok_4w_early, _ = ind_deranged_map(e4[46:65], w4[48:67])
    assert ok_4w_early
    ok_4w_early_bad, _ = ind_deranged_map(e4[45:65], w4[47:67])
    assert not ok_4w_early_bad

    # 4. Independently verify Cluster 1 4-copy block (all 6 pairs + all 4 triangles)
    c1_copies = [('W1', 34), ('W1', 64), ('E2', 39), ('E2', 74)]
    c1_maps = {}
    for i in range(4):
        for j in range(i + 1, 4):
            p1, s1 = c1_copies[i]
            p2, s2 = c1_copies[j]
            ok, mp = ind_deranged_map(corpus[p1][s1:s1 + 23], corpus[p2][s2:s2 + 23])
            assert ok and len(mp) == 18
            c1_maps[(i, j)] = mp
    for i in range(4):
        for j in range(i + 1, 4):
            for k in range(j + 1, 4):
                p1, s1 = c1_copies[i]
                assert all(c1_maps[(j, k)][c1_maps[(i, j)][corpus[p1][s1 + t]]] == c1_maps[(i, k)][corpus[p1][s1 + t]] for t in range(23))

    audit = {
        'experiment_id': 'N1055',
        'status': 'PASS',
        'result_sha256': fsha(RESULT_PATH),
        'checker_sha256': fsha(Path(__file__)),
        'checks': {
            'hashes_verified': True,
            'all_45_panel_pairs_and_32_controls_verified': True,
            'cluster2_3way_triangle_and_w4_67_indel_0of9_verified': True,
            'e4_46_65_w4_48_67_shift_p2_verified': True,
            'cluster1_4copy_6pairs_4triangles_verified': True,
        },
    }
    ap = EXP_DIR / 'audit.json'
    ap.write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print('N1055 INDEPENDENT AUDIT PASS ->', ap)
    print('AuditSHA256=', fsha(ap))
    print('ResultSHA256=', fsha(RESULT_PATH))


if __name__ == '__main__':
    main()
