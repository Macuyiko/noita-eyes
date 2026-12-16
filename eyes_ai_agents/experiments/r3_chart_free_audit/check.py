"""Independent auditor for N1049 (does NOT import run.py)."""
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
SAMPLES_PATH = EXP_DIR / 'samples.json'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


def fsha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ind_circ_dist(k: int, s: int) -> int:
    m = (k * s) % 83
    return m if m <= 41 else 83 - m


def ind_min_hitting(ivs: list[tuple[int, int]]) -> int:
    """Independent interval hitting set (sort by end, pick end-1, also assert every interval is hit)."""
    if not ivs:
        return 0
    s_ivs = sorted(ivs, key=lambda x: (x[1], x[0]))
    pts = []
    for a, b in s_ivs:
        if not pts or pts[-1] < a:
            pts.append(b - 1)
    # Verify feasibility: every interval hit
    for a, b in ivs:
        assert any(a <= p < b for p in pts)
    # Verify dual lower bound: greedy mutually disjoint intervals have exact same cardinality!
    disj = []
    last_end = -1
    for a, b in s_ivs:
        if a >= last_end:
            disj.append((a, b))
            last_end = b
    assert len(disj) == len(pts), 'Primal-dual interval hitting mismatch'
    return len(pts)


def ind_forced_spaces(corpus: dict[str, list[int]], s: int, K: int) -> int:
    tot = 0
    for nm in NAMES:
        b = corpus[nm][1:]
        n = len(b)
        ivs = []
        for i in range(n):
            vi = b[i]
            for j in range(i + 1, n):
                if b[j] == vi and ind_circ_dist(j - i, s) > K - 2:
                    ivs.append((i, j))
        tot += ind_min_hitting(ivs)
    return tot


def ind_verify_cert(cert: list[list[int]], deltas: dict[int, int]) -> bool:
    """Independently verify that a certificate of edges (u, v, wid) is inconsistent under q(v)-q(u)=delta_w (mod 83).

    Wait: a certificate is valid iff the subgraph on its edges has NO injective assignment q: V -> Z/83Z
    satisfying q(v) - q(u) == delta_w (mod 83) for every edge!
    """
    adj: dict[int, list[tuple[int, int]]] = {}
    for u, v, wid in cert:
        d = deltas[wid]
        adj.setdefault(u, []).append((v, d))
        adj.setdefault(v, []).append((u, (-d) % 83))
    # BFS potential check on each component
    vis = set()
    for root in adj:
        if root in vis:
            continue
        pot = {root: 0}
        seen_pots = {0: root}
        q = [root]
        while q:
            u = q.pop(0)
            vis.add(u)
            for v, w in adj[u]:
                np = (pot[u] + w) % 83
                if v in pot:
                    if pot[v] != np:
                        return True  # nonzero cycle contradiction!
                else:
                    if np in seen_pots:
                        return True  # distinct vertices forced equal mod 83!
                    pot[v] = np
                    seen_pots[np] = v
                    q.append(v)
    return False


def main() -> None:
    res = json.loads(RESULT_PATH.read_text(encoding='utf-8'))
    samples = json.loads(SAMPLES_PATH.read_text(encoding='utf-8'))
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    controls = json.loads(CONTROLS_PATH.read_text(encoding='utf-8'))

    # 1. Hashes
    assert res['hashes']['corpus_json'] == fsha(CORPUS_PATH)
    assert res['hashes']['n770_controls_json'] == fsha(CONTROLS_PATH)
    assert res['hashes']['plan_md'] == fsha(PLAN_PATH)
    assert res['hashes']['run_py'] == fsha(RUN_PATH)

    # 2. Verify actual body lags 1..8
    act_lags = [0] * 8
    for nm in NAMES:
        b = corpus[nm][1:]
        for k in range(1, 9):
            act_lags[k - 1] += sum(1 for i in range(len(b) - k) if b[i] == b[i + k])
    assert act_lags == res['actual_body_lags_1_8'] == [0, 5, 9, 26, 11, 12, 12, 11]

    # 3. Independently verify ALL 41 strides of Part A (primal-dual exact hitting set) for K=27 and K=37!
    for K_key, K_val in [('K27', 27), ('K37', 37)]:
        rows = res['part_a_forced_spaces'][K_key]
        assert len(rows) == 41
        for r in rows:
            ind_fs = ind_forced_spaces(corpus, r['s'], K_val)
            assert ind_fs == r['min_forced_spaces'], f'Forced spaces mismatch K={K_val} s={r["s"]}'

    # Verify control comparison for K37_s37 and K27_s31 independently across all 32 controls
    for K, s in [(27, 31), (37, 37)]:
        cvals = sorted(ind_forced_spaces(c['full'], s, K) for c in controls)
        rec = res['part_a_forced_spaces']['control_comparison'][f'K{K}_s{s}']
        assert rec['ctrl_min'] == cvals[0] and rec['ctrl_median'] == cvals[16] and rec['ctrl_max'] == cvals[-1]

    # 4. Independently re-encrypt and verify saved Part B seed-0 samples (K=27 and K=37) + P0-invariance check!
    for kkey in ('K27', 'K37'):
        smp = samples[kkey]
        s = smp['s']
        K = smp['K']
        G = smp['G']
        rs = [(x + s) % 83 for x in range(83)]
        # Re-encrypt with BOTH identity P0 and a random nontrivial P0_alt, proving lag counts are 100% identical!
        p0_alt = [(17 * x + 29) % 83 for x in range(83)]
        ct_id = {}
        ct_alt = {}
        for nm in NAMES:
            P1 = list(range(83))
            P2 = p0_alt[:]
            c1, c2 = [], []
            for p in smp['pts'][nm]:
                c1.append(P1[p])
                c2.append(P2[p])
                step = G if p == 0 else rs
                P1 = [P1[step[x]] for x in range(83)]
                P2 = [P2[step[x]] for x in range(83)]
            ct_id[nm] = [smp['ct'][nm][0]] + c1
            ct_alt[nm] = [smp['ct'][nm][0]] + c2
            assert ct_id[nm] == smp['ct'][nm]
        # Verify identical lags under P0_id and P0_alt
        l1 = [sum(sum(1 for i in range(len(ct_id[nm]) - 1 - k) if ct_id[nm][1 + i] == ct_id[nm][1 + i + k]) for nm in NAMES) for k in range(1, 9)]
        l2 = [sum(sum(1 for i in range(len(ct_alt[nm]) - 1 - k) if ct_alt[nm][1 + i] == ct_alt[nm][1 + i + k]) for nm in NAMES) for k in range(1, 9)]
        assert l1 == l2 == smp['lags'] and l1[0] == 0
        assert ind_forced_spaces(ct_id, s, K) == ind_forced_spaces(ct_alt, s, K) == smp['forced_spaces'] <= smp['actual_spaces']

    # 5. Independently verify ALL Part C disjoint conflict certificates directly against data/corpus.json!
    # Build exact legal edge lookup per window from data/corpus.json
    win_edge_sets = {
        1: set(zip(corpus['E2'][39:71], corpus['E2'][74:106])),
        3: set(zip(corpus['E4'][68:102], corpus['W4'][71:105])),
        5: set(zip(corpus['W1'][29:57], corpus['E2'][34:62])),
    }
    deltas = {1: 35, 3: 3, 5: 5}
    for label, entry in res['part_c_disjoint_cyclic_conflicts'].items():
        certs = entry['certificates']
        assert len(certs) == entry['disjoint_conflict_lower_bound']
        used_edges = set()
        for cert in certs:
            assert ind_verify_cert(cert, deltas), f'Invalid conflict cert in {label}: {cert}'
            for u, v, wid in cert:
                assert (u, v) in win_edge_sets[wid], f'Edge {(u, v)} not in window {wid}'
                assert (u, v, wid) not in used_edges, f'Non-disjoint edge {(u, v, wid)} in {label}'
                used_edges.add((u, v, wid))

    # Negative certificate check: a single consistent edge MUST fail ind_verify_cert
    assert not ind_verify_cert([[6, 41, 1]], deltas)

    audit = {
        'experiment_id': 'N1049',
        'status': 'PASS',
        'result_sha256': fsha(RESULT_PATH),
        'samples_sha256': fsha(SAMPLES_PATH),
        'checker_sha256': fsha(Path(__file__)),
        'checks': {
            'hashes_verified': True,
            'actual_body_lags_verified': True,
            'all_82_primal_dual_forced_space_bounds_verified': True,
            'control_forced_space_comparisons_verified': True,
            'p0_invariance_and_samples_verified': True,
            'all_part_c_disjoint_conflict_certificates_source_verified': True,
            'negative_certificate_rejected': True,
        },
    }
    ap_out = EXP_DIR / 'audit.json'
    ap_out.write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print('N1049 INDEPENDENT AUDIT PASS ->', ap_out)
    print('AuditSHA256=', fsha(ap_out))
    print('ResultSHA256=', fsha(RESULT_PATH))


if __name__ == '__main__':
    main()
