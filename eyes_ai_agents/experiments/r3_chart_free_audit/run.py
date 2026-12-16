"""N1049: Chart-free (arbitrary-P0, arbitrary-G) structural & lag-spectrum audit of R3 ciphers."""
from __future__ import annotations

import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = {'E1': 99, 'W1': 103, 'E2': 118, 'W2': 102, 'E3': 137, 'W3': 124, 'E4': 119, 'W4': 120, 'E5': 114}
HEADERS = {'E1': 50, 'W1': 80, 'E2': 36, 'W2': 76, 'E3': 63, 'W3': 34, 'E4': 27, 'W4': 77, 'E5': 33}

ALPHABET_27 = ' abcdefghijklmnopqrstuvwxyz'
ALPHABET_37 = ' abcdefghijklmnopqrstuvwxyz0123456789'
SPACE_ID = 0

WORDS_27 = [
    'the', 'and', 'of', 'to', 'in', 'is', 'it', 'that', 'was', 'for', 'on', 'with',
    'as', 'at', 'by', 'this', 'from', 'or', 'are', 'not', 'be', 'have', 'one', 'all',
    'they', 'were', 'we', 'there', 'can', 'an', 'each', 'which', 'their', 'if', 'will',
    'more', 'when', 'time', 'only', 'into', 'over', 'such', 'after', 'first', 'would',
    'about', 'other', 'these', 'could', 'state', 'light', 'stone', 'water', 'north',
    'south', 'river', 'field', 'house', 'table', 'clock', 'wheel', 'glass', 'paper',
]
WORDS_37 = WORDS_27 + ['12', '45', '89', '03', '67']

SEEDS = list(range(104900, 104916))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def circ_dist(k: int, s: int) -> int:
    r = (k * s) % 83
    return min(r, 83 - r)


def min_hitting_set_intervals(intervals: list[tuple[int, int]]) -> list[int]:
    """Exact O(m log m) minimum hitting set for half-open integer intervals [a, b)."""
    if not intervals:
        return []
    # Sort by right endpoint b ascending
    ivs = sorted(intervals, key=lambda x: (x[1], x[0]))
    hits: list[int] = []
    for a, b in ivs:
        if not hits or hits[-1] < a:
            hits.append(b - 1)
    return hits


def forced_spaces_for_corpus(corpus: dict[str, list[int]], s: int, K: int) -> dict:
    """Exact P0-free, G-free forced space lower bound across all 9 panel bodies."""
    max_diff = K - 2
    total_forced = 0
    total_intervals = 0
    per_panel = {}
    for nm in NAMES:
        body = corpus[nm][1:]
        n = len(body)
        ivs = []
        # Any pair i < j with body[i] == body[j] and circ_dist(j - i, s) > K - 2 forces a space in [i, j)
        by_val: dict[int, list[int]] = {}
        for idx, v in enumerate(body):
            by_val.setdefault(v, []).append(idx)
        for idxs in by_val.values():
            if len(idxs) < 2:
                continue
            for a_i in range(len(idxs)):
                i = idxs[a_i]
                for b_i in range(a_i + 1, len(idxs)):
                    j = idxs[b_i]
                    if circ_dist(j - i, s) > max_diff:
                        ivs.append((i, j))
        hits = min_hitting_set_intervals(ivs)
        total_forced += len(hits)
        total_intervals += len(ivs)
        per_panel[nm] = len(hits)
    return {
        's': s,
        'K': K,
        'd1': circ_dist(1, s),
        'd2': circ_dist(2, s),
        'd3': circ_dist(3, s),
        'd4': circ_dist(4, s),
        'universal_no_double': circ_dist(1, s) > max_diff,
        'cross_burst_lag2_forces_space': circ_dist(2, s) > max_diff,
        'total_forbidden_intervals': total_intervals,
        'min_forced_spaces': total_forced,
        'forced_space_rate': total_forced / 1027.0,
        'per_panel': per_panel,
    }


def compose_perm(p: list[int], q: list[int]) -> list[int]:
    return [p[q[x]] for x in range(83)]


def random_disjoint_G(rng: random.Random, K: int, s: int) -> list[int]:
    rs = [(x + s) % 83 for x in range(83)]
    allowed = list(range(1, 83))
    while True:
        rng.shuffle(allowed)
        front = allowed[:K]
        rest = [v for v in range(83) if v not in set(front)]
        rng.shuffle(rest)
        g = front + rest
        if compose_perm(g, rs) != compose_perm(rs, g):
            return g


def gen_prose(rng: random.Random, length: int, K: int) -> list[int]:
    alpha = ALPHABET_27 if K == 27 else ALPHABET_37
    wlist = WORDS_27 if K == 27 else WORDS_37
    cmap = {c: i for i, c in enumerate(alpha)}
    parts = []
    cur = 0
    while cur < length:
        w = rng.choice(wlist)
        if parts:
            parts.append(' ')
            cur += 1
        parts.append(w)
        cur += len(w)
    return [cmap[c] for c in ''.join(parts)[:length]]


def r3_encrypt_corpus_id_p0(pts: dict[str, list[int]], s: int, g: list[int]) -> dict[str, list[int]]:
    """Encrypt with P0 = identity (since lag counts & forced spaces are 100% P0-invariant!)."""
    rs = [(x + s) % 83 for x in range(83)]
    out = {}
    for nm in NAMES:
        P = list(range(83))
        ct = []
        for p in pts[nm]:
            ct.append(P[p])
            P = compose_perm(P, g if p == SPACE_ID else rs)
        out[nm] = [HEADERS[nm]] + ct
    return out


def measure_body_lags_1_8(corpus: dict[str, list[int]]) -> list[int]:
    lags = [0] * 8
    for nm in NAMES:
        b = corpus[nm][1:]
        n = len(b)
        for k in range(1, 9):
            lags[k - 1] += sum(1 for i in range(n - k) if b[i] == b[i + k])
    return lags


def screen_lag_spectra(K: int, strides: list[int]) -> tuple[dict, dict]:
    """Screen all universal-no-double strides for K across 16 fresh planted R3 corpora."""
    # Pre-generate 16 fresh planted plaintexts (realistic English prose, exact lengths, shared openings matching actual)
    pts_by_seed = {}
    actual_spaces_by_seed = {}
    for seed in SEEDS:
        rng = random.Random(seed + K * 1000)
        pts = {nm: gen_prose(rng, LENGTHS[nm] - 1, K) for nm in NAMES}
        # Include the actual nested opening hierarchy so shared-prefix lag effects match data/corpus.json!
        c02 = gen_prose(rng, 2, K)
        ga = c02 + gen_prose(rng, 22, K)
        for nm in ('E1', 'W1', 'E2'):
            pts[nm][0:24] = ga[:]
        gb = c02 + gen_prose(rng, 3, K)
        for nm in ('W2', 'E3', 'W3', 'E4', 'W4', 'E5'):
            pts[nm][0:5] = gb[:]
        gb2 = gb + gen_prose(rng, 4, K)
        for nm in ('E3', 'E4', 'W4', 'E5'):
            pts[nm][0:9] = gb2[:]
        gb3 = gb2 + gen_prose(rng, 11, K)
        for nm in ('E4', 'W4', 'E5'):
            pts[nm][0:20] = gb3[:]
        pts_by_seed[seed] = pts
        actual_spaces_by_seed[seed] = sum(p.count(SPACE_ID) for p in pts.values())

    summary_by_s = {}
    seed0_sample = None

    for s in strides:
        lag_runs = []
        forced_checks_ok = 0
        for seed in SEEDS:
            krng = random.Random(seed * 100 + K * 10 + s)
            g = random_disjoint_G(krng, K, s)
            ct = r3_encrypt_corpus_id_p0(pts_by_seed[seed], s, g)
            lags = measure_body_lags_1_8(ct)
            assert lags[0] == 0, f'Universal no-double failed K={K} s={s}'
            # Verify Part A theorem: forced_spaces <= actual_spaces on EVERY planted corpus!
            fs = forced_spaces_for_corpus(ct, s, K)
            assert fs['min_forced_spaces'] <= actual_spaces_by_seed[seed]
            forced_checks_ok += 1
            lag_runs.append(lags)
            if seed == SEEDS[0] and s == strides[0]:
                seed0_sample = {'seed': seed, 'K': K, 's': s, 'G': g, 'pts': pts_by_seed[seed], 'ct': ct, 'lags': lags, 'forced_spaces': fs['min_forced_spaces'], 'actual_spaces': actual_spaces_by_seed[seed]}

        def med(vals):
            sv = sorted(vals)
            return sv[len(sv) // 2]

        med_lags = [med([r[k] for r in lag_runs]) for k in range(8)]
        lag2_le7 = sum(1 for r in lag_runs if r[1] <= 7)
        lag3_6_14 = sum(1 for r in lag_runs if 6 <= r[2] <= 14)
        lag2_lt_lag3 = sum(1 for r in lag_runs if r[1] < r[2])
        joint_match = sum(1 for r in lag_runs if r[1] <= 7 and 6 <= r[2] <= 14 and r[1] < r[2])
        summary_by_s[str(s)] = {
            'd2': circ_dist(2, s),
            'd3': circ_dist(3, s),
            'd4': circ_dist(4, s),
            'median_lags_1_8': med_lags,
            'lag2_range': [min(r[1] for r in lag_runs), max(r[1] for r in lag_runs)],
            'lag3_range': [min(r[2] for r in lag_runs), max(r[2] for r in lag_runs)],
            'lag2_le_7_hits': lag2_le7,
            'lag3_6_14_hits': lag3_6_14,
            'lag2_lt_lag3_hits': lag2_lt_lag3,
            'joint_lag2_lag3_match': joint_match,
            'forced_space_theorem_pass': f'{forced_checks_ok}/{len(SEEDS)}',
        }
    return summary_by_s, seed0_sample


# ---------------- Part C: Exact Edge-Disjoint Cyclic Conflict Lower Bounds ----------------

def extract_window_edges(corpus: dict[str, list[int]], pa: str, sa: int, pb: str, sb: int, ln: int, w_id: int) -> list[tuple[int, int, int]]:
    seen = set()
    edges = []
    for k in range(ln):
        u, v = corpus[pa][sa + k], corpus[pb][sb + k]
        if (u, v) not in seen:
            seen.add((u, v))
            edges.append((u, v, w_id))
    return edges


def find_shortest_fixed_offset_conflict(edges: list[tuple[int, int, int]], deltas: dict[int, int]) -> list[int] | None:
    """Find a shortest conflicting cycle or collision (q(u)==q(v) for u!=v) under q(y)-q(x)=delta_w (mod 83).

    Returns list of edge indices forming an exact minimal conflict certificate, or None if consistent.
    """
    adj: dict[int, list[tuple[int, int, int]]] = {}
    for ei, (u, v, wid) in enumerate(edges):
        d = deltas[wid]
        adj.setdefault(u, []).append((v, d, ei))
        adj.setdefault(v, []).append((u, (-d) % 83, ei))

    # BFS from each unvisited vertex to build shortest-path spanning tree and detect any cycle with nonzero weight
    # OR two distinct vertices reaching the same potential mod 83!
    visited_global: set[int] = set()
    best_cert: list[int] | None = None

    for root in sorted(adj):
        if root in visited_global:
            continue
        pot = {root: 0}
        parent: dict[int, tuple[int, int] | None] = {root: None}  # node -> (prev_node, edge_idx)
        by_pot: dict[int, int] = {0: root}
        queue = [root]
        q_idx = 0

        def path_edges(node: int) -> list[int]:
            es = []
            cur = node
            while parent[cur] is not None:
                pnode, ei = parent[cur]
                es.append(ei)
                cur = pnode
            return es

        def tree_path_symdiff(u: int, v: int) -> list[int]:
            eu = set(path_edges(u))
            ev = set(path_edges(v))
            return sorted(eu ^ ev)

        while q_idx < len(queue):
            u = queue[q_idx]
            q_idx += 1
            visited_global.add(u)
            for v, w, ei in adj[u]:
                cand_pot = (pot[u] + w) % 83
                if v not in pot:
                    if cand_pot in by_pot:
                        # Collision: distinct vertices v and by_pot[cand_pot] forced to equal potential!
                        other = by_pot[cand_pot]
                        cert = sorted(set(tree_path_symdiff(u, other)) | {ei})
                        if best_cert is None or len(cert) < len(best_cert):
                            best_cert = cert
                    pot[v] = cand_pot
                    parent[v] = (u, ei)
                    by_pot.setdefault(cand_pot, v)
                    queue.append(v)
                else:
                    if pot[v] != cand_pot:
                        # Nonzero cycle!
                        cert = sorted(set(tree_path_symdiff(u, v)) | {ei})
                        if best_cert is None or len(cert) < len(best_cert):
                            best_cert = cert
    return best_cert


def disjoint_fixed_offset_packing(edges: list[tuple[int, int, int]], deltas: dict[int, int]) -> list[list[tuple[int, int, int]]]:
    """Iteratively extract shortest edge-disjoint conflict certificates -> exact lower bound on bad edges."""
    remaining = list(range(len(edges)))
    certs = []
    while True:
        sub_edges = [edges[i] for i in remaining]
        c_local = find_shortest_fixed_offset_conflict(sub_edges, deltas)
        if c_local is None:
            break
        orig_idxs = [remaining[i] for i in c_local]
        certs.append([edges[i] for i in orig_idxs])
        rm = set(orig_idxs)
        remaining = [i for i in remaining if i not in rm]
    return certs


def calibrate_hitting_and_packing() -> dict:
    # 1. Brute-force verify min_hitting_set_intervals on 64 random small interval sets (n <= 12)
    rng = random.Random(104999)
    for _ in range(64):
        n = 12
        ivs = []
        for _ in range(rng.randrange(1, 10)):
            a = rng.randrange(0, n - 1)
            b = rng.randrange(a + 1, n)
            ivs.append((a, b))
        greedy_sz = len(min_hitting_set_intervals(ivs))
        # Exhaustive minimum over 2^12 bitmasks
        best_bf = n + 1
        for mask in range(1 << n):
            cnt = mask.bit_count()
            if cnt >= best_bf:
                continue
            if all(any((mask >> p) & 1 for p in range(a, b)) for a, b in ivs):
                best_bf = cnt
        assert greedy_sz == best_bf

    # 2. Synthetic cyclic + k-corrupted edge packing calibration
    # True q(x) = x, delta_0 = 5, delta_1 = 35; corrupt 2 disjoint edges
    syn_edges = [(x, (x + 5) % 83, 0) for x in range(15)] + [(x, (x + 35) % 83, 1) for x in range(15)]
    assert len(disjoint_fixed_offset_packing(syn_edges, {0: 5, 1: 35})) == 0
    syn_bad = syn_edges[:]
    syn_bad[0] = (0, 12, 0)  # corrupted edge 1
    syn_bad[1] = (1, 19, 0)  # corrupted edge 2
    certs = disjoint_fixed_offset_packing(syn_bad, {0: 5, 1: 35})
    assert len(certs) == 2

    return {'hitting_set_64_oracles_pass': True, 'cyclic_packing_calibration_pass': True}


def main() -> None:
    t0 = time.perf_counter()
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    controls = json.loads(CONTROLS_PATH.read_text(encoding='utf-8'))

    cal = calibrate_hitting_and_packing()
    actual_lags = measure_body_lags_1_8(corpus)

    # Part A: Exact P0-free, G-free forced-space lower bounds across ALL 41 strides s=1..41
    part_a_k27 = [forced_spaces_for_corpus(corpus, s, 27) for s in range(1, 42)]
    part_a_k37 = [forced_spaces_for_corpus(corpus, s, 37) for s in range(1, 42)]

    # Compare Part A at key strides (27, 31, 34, 37, 41) against 32 N770 controls
    ctrl_forced_summary = {}
    for K, s in [(27, 27), (27, 31), (27, 37), (37, 37), (37, 41)]:
        cvals = sorted(forced_spaces_for_corpus(c['full'], s, K)['min_forced_spaces'] for c in controls)
        act_v = forced_spaces_for_corpus(corpus, s, K)['min_forced_spaces']
        ctrl_forced_summary[f'K{K}_s{s}'] = {
            'actual': act_v,
            'ctrl_min': cvals[0],
            'ctrl_median': cvals[16],
            'ctrl_max': cvals[-1],
        }

    # Part B: Complete P0-free lag-1..8 spectrum screen across all universal-no-double strides
    part_b_k27, sample_k27 = screen_lag_spectra(27, list(range(27, 42)))
    part_b_k37, sample_k37 = screen_lag_spectra(37, list(range(37, 42)))

    # Part C: Exact disjoint fixed-offset cyclic-conflict lower bounds on H1, H3, H5
    e_h1 = extract_window_edges(corpus, 'E2', 39, 'E2', 74, 32, 1)
    e_h3 = extract_window_edges(corpus, 'E4', 68, 'W4', 71, 34, 3)
    e_h5 = extract_window_edges(corpus, 'W1', 29, 'E2', 34, 28, 5)
    deltas = {1: 35, 3: 3, 5: 5}
    part_c = {}
    for label, elist in [
        ('H5_H1', e_h5 + e_h1),
        ('H5_H3', e_h5 + e_h3),
        ('H1_H3', e_h1 + e_h3),
        ('H1_H3_H5', e_h1 + e_h3 + e_h5),
    ]:
        certs = disjoint_fixed_offset_packing(elist, deltas)
        part_c[label] = {
            'total_edges': len(elist),
            'disjoint_conflict_lower_bound': len(certs),
            'certificates': certs,
        }

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1049',
        'schema': 'r3-chart-free-audit-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'n770_controls_json': sha256_file(CONTROLS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'calibrations': cal,
        'actual_body_lags_1_8': actual_lags,
        'part_a_forced_spaces': {
            'K27': part_a_k27,
            'K37': part_a_k37,
            'control_comparison': ctrl_forced_summary,
        },
        'part_b_lag_spectra': {
            'K27_strides_27_41': part_b_k27,
            'K37_strides_37_41': part_b_k37,
        },
        'part_c_disjoint_cyclic_conflicts': part_c,
    }
    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    (EXP_DIR / 'samples.json').write_text(json.dumps({'K27': sample_k27, 'K37': sample_k37}, indent=2), encoding='utf-8')
    print(f'N1049 DONE in {elapsed:.2f}s')


if __name__ == '__main__':
    main()
