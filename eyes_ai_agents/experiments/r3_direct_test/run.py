"""N1048: Direct exhaustive affine-deck screen (Part A) and arbitrary-P0 H5-horizon embedding audit (Part B)
for compact R3 space-triggered right-update ciphers on data/corpus.json.
"""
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
PLAN_PATH = EXP_DIR / 'PLAN.md'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = {'E1': 99, 'W1': 103, 'E2': 118, 'W2': 102, 'E3': 137, 'W3': 124, 'E4': 119, 'W4': 120, 'E5': 114}
HEADERS = {'E1': 50, 'W1': 80, 'E2': 36, 'W2': 76, 'E3': 63, 'W3': 34, 'E4': 27, 'W4': 77, 'E5': 33}

ALPHABET = ' abcdefghijklmnopqrstuvwxyz0123456789'
CHAR_TO_ID = {c: i for i, c in enumerate(ALPHABET)}
SPACE_ID = 0
STRIDES = list(range(37, 47))  # 37..46 (all 10 universal-no-double strides for K=37)
G_NAMES = ('G_SWAP01', 'G_REV37', 'G_REV_TAIL', 'G_FARO82', 'G_MONGEAN', 'G_INV83')

WORDS_GEN = [
    'the', 'and', 'of', 'to', 'in', 'is', 'it', 'that', 'was', 'for', 'on', 'with',
    'as', 'at', 'by', 'this', 'from', 'or', 'are', 'not', 'be', 'have', 'one', 'all',
    'they', 'were', 'we', 'there', 'can', 'an', 'each', 'which', 'their', 'if', 'will',
    'more', 'when', 'time', 'only', 'into', 'over', 'such', 'after', 'first', 'would',
    'about', 'other', 'these', 'could', 'state', 'light', 'stone', 'water', 'north',
    'south', 'river', 'field', 'house', 'table', 'clock', 'wheel', 'glass', 'paper',
    '12', '45', '89', '03', '67',
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def invert_perm(p: list[int]) -> list[int]:
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[v] = i
    return inv


def compose_perm(p: list[int], q: list[int]) -> list[int]:
    return [p[q[x]] for x in range(len(p))]


def rot_perm(s: int) -> list[int]:
    return [(x + s) % 83 for x in range(83)]


def build_G(gname: str, s: int) -> list[int]:
    """Build exact concrete non-affine space-trigger permutation G on 0..82 with 0 not in G[0..36]."""
    rs = rot_perm(s)
    if gname == 'G_SWAP01':
        sw = list(range(83))
        sw[0], sw[1] = 1, 0
        g = compose_perm(rs, sw)
    elif gname == 'G_REV37':
        rv = list(range(36, -1, -1)) + list(range(37, 83))
        g = compose_perm(rs, rv)
    elif gname == 'G_REV_TAIL':
        rv = list(range(41)) + list(range(82, 40, -1))
        g = compose_perm(rv, rs)
    elif gname == 'G_FARO82':
        # Out-faro on 1..82 fixing 0: [0, 1, 42, 2, 43, ..., 41, 82]
        faro = [0]
        for k in range(41):
            faro.append(1 + k)
            faro.append(42 + k)
        g = compose_perm(faro, rs)
    elif gname == 'G_MONGEAN':
        # Standard Mongean shuffle on 0..82: [82, 80, ..., 2, 0, 1, 3, ..., 81]
        # 0 is at index 41, so 0 not in G_MONGEAN[0..36] automatically!
        g = list(range(82, -1, -2)) + list(range(1, 82, 2))
    elif gname == 'G_INV83':
        # inv83(R_s(x)): since R_s[0..36] = [s..s+36] avoids 0 for s in 37..46, inv83 avoids 0 on 0..36!
        inv_tbl = [0] + [pow(x, 81, 83) for x in range(1, 83)]
        g = [inv_tbl[rs[x]] for x in range(83)]
    else:
        raise ValueError(gname)

    assert len(set(g)) == 83, f'{gname} not a bijection'
    assert SPACE_ID not in g[:37], f'{gname} s={s} violates universal no-double after space'
    assert compose_perm(g, rs) != compose_perm(rs, g), f'{gname} s={s} commutes with R_s'
    return g


def r3_encrypt_panel(pt: list[int], p0: list[int], s: int, g: list[int]) -> list[int]:
    rs = rot_perm(s)
    P = p0[:]
    ct = []
    for p in pt:
        ct.append(P[p])
        P = compose_perm(P, g if p == SPACE_ID else rs)
    return ct


def r3_decrypt_check_fast(
    bodies_ct: dict[str, list[int]],
    a: int,
    b: int,
    s: int,
    g_inv: list[int],
    panel_order: tuple[str, ...] = NAMES,
) -> tuple[bool, dict]:
    """Fast exact check of affine P0[x] = (a*x + b) % 83 using incremental inverse permutation tracking.

    Note: P_{t+1} = P_t o M  =>  P_{t+1}^-1 = M^-1 o P_t^-1!
    Instead of inverting P_t at every step, track a single integer p = P_t^-1[c_t] only when needed?
    Even faster: track state S_t = M_t^-1 o ... o M_0^-1 as a permutation? Wait: most keys fail at t=0..2!
    At t=0: p0_inv(c) = a_inv * (c - b) mod 83!
    So we apply M^-1 on the fly ONLY to the single integer c_t? NO: P_t^-1(c_t) = M_{t-1}^-1(... M_0^-1(P_0^-1(c_t)))!
    WAIT A SECOND! Look at that identity:
      P_t = P_0 o M_0 o M_1 o ... o M_{t-1}
      => P_t^-1(c) = M_{t-1}^-1( ... M_1^-1( M_0^-1( P_0^-1(c) ) ) ... )!
    And when M_k is R_s (non-space), M_k^-1(x) = (x - s) mod 83!
    When M_k is G (space), M_k^-1(x) = g_inv[x]!
    Even better: we can just maintain the inverse map `invP` ONLY if step 0 AND step 1 pass!
    Checking t=0 (`a_inv*(c0 - b) % 83 < 37`) rejects 55.4% in 1 integer op!
    Checking t=1 (`(t0_val - s or g_inv)` on `c1`) rejects 80% in 2 integer ops!
    """
    a_inv = pow(a, 81, 83)
    s_neg = (83 - s) % 83
    max_t_reached = 0

    for nm in panel_order:
        ct = bodies_ct[nm]
        # Fast pre-check t=0, 1, 2 without allocating full 83-element array
        ops: list[int] = []  # 0 = rot, 1 = g_inv; wait: we can fold consecutive rots!
        rot_acc = 0
        # Actually, maintain `invP` lazily only after surviving t=0,1,2!
        p0 = (a_inv * (ct[0] - b)) % 83
        if p0 >= 37:
            return False, {'panel': nm, 'pos': 1, 'bad_p': p0}
        if p0 == 0:
            ops.append(1)
        else:
            rot_acc = (rot_acc + s_neg) % 83

        # t = 1
        x1 = (a_inv * (ct[1] - b)) % 83
        p1 = g_inv[x1] if ops else (x1 + rot_acc) % 83
        if p1 >= 37:
            return False, {'panel': nm, 'pos': 2, 'bad_p': p1}
        if p1 == 0:
            if rot_acc:
                ops.append(-rot_acc)
                rot_acc = 0
            ops.append(1)
        else:
            rot_acc = (rot_acc + s_neg) % 83

        # t = 2
        x2 = (a_inv * (ct[2] - b)) % 83
        for op in ops:
            x2 = g_inv[x2] if op == 1 else (x2 - op) % 83
        p2 = (x2 + rot_acc) % 83
        if p2 >= 37:
            return False, {'panel': nm, 'pos': 3, 'bad_p': p2}

        # Survived 3 steps (only ~8.9% of keys reach here!): now track full invP[c] in O(1) lookup!
        # Wait: even faster — apply history directly or build invP once!
        # Wait: for t >= 3, applying `ops` of length <= ~20 is faster than copying 83-element array when fail is at t=3..6!
        if p2 == 0:
            if rot_acc:
                ops.append(-rot_acc)
                rot_acc = 0
            ops.append(1)
        else:
            rot_acc = (rot_acc + s_neg) % 83

        for t in range(3, len(ct)):
            x = (a_inv * (ct[t] - b)) % 83
            for op in ops:
                x = g_inv[x] if op == 1 else (x - op) % 83
            pt_val = (x + rot_acc) % 83
            if pt_val >= 37:
                return False, {'panel': nm, 'pos': t + 1, 'bad_p': pt_val}
            if pt_val == 0:
                if rot_acc:
                    ops.append(-rot_acc)
                    rot_acc = 0
                ops.append(1)
            else:
                rot_acc = (rot_acc + s_neg) % 83
        if len(ct) > max_t_reached:
            max_t_reached = len(ct)

    return True, {'max_t': max_t_reached}


def screen_affine_p0(corpus: dict[str, list[int]], panel_order: tuple[str, ...] = NAMES) -> dict:
    """Exhaustively screen all 6 * 10 * 6806 = 408,360 affine-P0 R3 keys."""
    bodies = {nm: corpus[nm][1:] for nm in NAMES}
    # Precompute a_inv for a=1..82
    a_invs = [0] + [pow(a, 81, 83) for a in range(1, 83)]
    c0_e1 = bodies[panel_order[0]][0]
    c1_e1 = bodies[panel_order[0]][1]

    survivors = []
    max_depth = 0
    best_fail = None
    total_tested = 0

    for gname in G_NAMES:
        for s in STRIDES:
            g = build_G(gname, s)
            g_inv = invert_perm(g)
            s_neg = (83 - s) % 83
            for a in range(1, 83):
                a_inv = a_invs[a]
                # Pre-filter b in 0..82 using t=0 on first panel (eliminates 46/83 immediately!)
                for b in range(83):
                    total_tested += 1
                    p0 = (a_inv * (c0_e1 - b)) % 83
                    if p0 >= 37:
                        continue
                    x1 = (a_inv * (c1_e1 - b)) % 83
                    p1 = g_inv[x1] if p0 == 0 else (x1 + s_neg) % 83
                    if p1 >= 37:
                        continue
                    ok, info = r3_decrypt_check_fast(bodies, a, b, s, g_inv, panel_order=panel_order)
                    if ok:
                        survivors.append({'G': gname, 's': s, 'a': a, 'b': b})
                    else:
                        # Track deepest failure on first panel / overall
                        p_idx = panel_order.index(info['panel'])
                        score = p_idx * 200 + info['pos']
                        if score > max_depth:
                            max_depth = score
                            best_fail = {'G': gname, 's': s, 'a': a, 'b': b, **info}

    return {
        'total_tested': total_tested,
        'survivors_count': len(survivors),
        'survivors': survivors,
        'deepest_failure': best_fail,
    }


def partial_map_profile(seq_a: list[int], seq_b: list[int]) -> dict:
    """Decompose a valid deranged partial bijection into exact pure cycles and maximal directed paths."""
    fwd, bwd = {}, {}
    for x, y in zip(seq_a, seq_b):
        assert x != y and fwd.get(x, y) == y and bwd.get(y, x) == x
        fwd[x] = y
        bwd[y] = x
    visited = set()
    cycles = []
    paths = []
    for node in sorted(fwd):
        if node in visited:
            continue
        cur = node
        seen = {}
        seq = []
        while cur in fwd and cur not in seen and cur not in visited:
            seen[cur] = len(seq)
            seq.append(cur)
            cur = fwd[cur]
        if cur in seen:
            cyc = seq[seen[cur]:]
            cycles.append(cyc)
            visited.update(cyc)
    for st in sorted(k for k in fwd if k not in visited and k not in bwd):
        seq = [st]
        cur = st
        while cur in fwd:
            cur = fwd[cur]
            seq.append(cur)
        paths.append(seq)
        visited.update(seq)

    cycle_lens = sorted(len(c) for c in cycles)
    # Each path with V vertices has V-1 directed edges; to embed inside a cycle of M,
    # it occupies V vertices inside a cycle of length >= V (and strictly > 1 since all edges move).
    path_v_lens = sorted((len(p) for p in paths), reverse=True)
    return {
        'n_edges': len(fwd),
        'n_vertices': len(set(fwd) | set(bwd)),
        'cycles': cycles,
        'paths': paths,
        'cycle_lens': cycle_lens,
        'path_vertex_lens': path_v_lens,
    }


def perm_cycle_lengths(perm: list[int]) -> list[int]:
    vis = [False] * 83
    lens = []
    for i in range(83):
        if not vis[i]:
            cur = i
            c = 0
            while not vis[cur]:
                vis[cur] = True
                cur = perm[cur]
                c += 1
            lens.append(c)
    lens.sort(reverse=True)
    return lens


def can_embed_profile(cyc_lens_M: list[int], req_cycles: list[int], req_path_verts: list[int]) -> bool:
    """Exact necessary & sufficient bin-packing check for embedding partial permutation into M.

    - Each required pure cycle of length L consumes one entire cycle of exact length L in M.
    - Each required directed path of V vertices (>= 2) consumes V consecutive vertices from
      some remaining cycle of length >= V in M (multiple paths CAN share one cycle of M
      as long as the sum of their vertex counts <= cycle length, because a cycle of length C
      can hold disjoint arcs of vertex sizes v1, v2, ... iff sum(v_i) <= C and every v_i <= C
      — Wait: if two arcs of sizes v1, v2 with v1 + v2 == C are placed in a cycle of length C,
      the last vertex of arc 1 maps to the first vertex of arc 2, which is NOT forbidden because
      the last vertex of a path in a partial map is NOT in the domain `fwd`! So sum(v_i) <= C
      is EXACTLY necessary and sufficient!!).
    """
    rem = Counter(cyc_lens_M)
    for cl in req_cycles:
        if rem[cl] <= 0:
            return False
        rem[cl] -= 1
    # Remaining cycles of length >= 2 can hold paths (fixed points length 1 cannot hold any path since V >= 2)
    bins = []
    for length, count in rem.items():
        if length >= 2:
            bins.extend([length] * count)
    bins.sort(reverse=True)
    if sum(bins) < sum(req_path_verts):
        return False
    if not req_path_verts:
        return True
    if not bins or bins[0] < req_path_verts[0]:
        return False

    # Fast exact backtracking bin-pack (with deduplication of identical bin capacities)
    # Usually bins has 1..5 cycles, so this finishes in microseconds!
    n_items = len(req_path_verts)

    def dfs(idx: int) -> bool:
        if idx == n_items:
            return True
        v = req_path_verts[idx]
        seen_cap = set()
        for bi in range(len(bins)):
            cap = bins[bi]
            if cap < v or cap in seen_cap:
                continue
            seen_cap.add(cap)
            bins[bi] = cap - v
            if dfs(idx + 1):
                return True
            bins[bi] = cap
        return False

    return dfs(0)


def part_b_h5_horizon_audit(h5_profile: dict) -> dict:
    """Test ALL 6 G * 10 strides * 2^13 = 491,520 space patterns on W1[25:29) + E2[25:34) for ANY P0 in S_83."""
    req_c = h5_profile['cycle_lens']
    req_p = h5_profile['path_vertex_lens']

    by_g_s = {}
    total_tested = 0
    total_survivors = 0

    for gname in G_NAMES:
        g_surv = 0
        per_s = {}
        for s in STRIDES:
            rs = rot_perm(s)
            g = build_G(gname, s)
            # Precompute all 16 words of length 4 (W1[25:29)) and their inverses
            w4_invs = []
            for mask4 in range(16):
                W = list(range(83))
                for bit in range(4):
                    W = compose_perm(W, g if ((mask4 >> bit) & 1) else rs)
                w4_invs.append(invert_perm(W))
            # Precompute all 512 words of length 9 (E2[25:34))
            w9s = []
            for mask9 in range(512):
                W = list(range(83))
                for bit in range(9):
                    W = compose_perm(W, g if ((mask9 >> bit) & 1) else rs)
                w9s.append(W)

            # Deduplicate identical M = W9 o W4^-1 cycle-length signatures to speed up exact check
            sig_cache: dict[tuple[int, ...], bool] = {}
            surv_s = 0
            sample_surv = None
            for m9, W9 in enumerate(w9s):
                for m4, W4i in enumerate(w4_invs):
                    total_tested += 1
                    M = [W9[W4i[x]] for x in range(83)]
                    cl = tuple(perm_cycle_lengths(M))
                    ok = sig_cache.get(cl)
                    if ok is None:
                        ok = can_embed_profile(list(cl), req_c, req_p)
                        sig_cache[cl] = ok
                    if ok:
                        surv_s += 1
                        if sample_surv is None:
                            sample_surv = {'mask4': m4, 'mask9': m9, 'cycle_lens': list(cl)}
            per_s[str(s)] = {'survivors': surv_s, 'unique_cycle_types': len(sig_cache), 'sample': sample_surv}
            g_surv += surv_s
            total_survivors += surv_s
        by_g_s[gname] = {'total_survivors_of_81920': g_surv, 'by_stride': per_s}

    return {
        'total_tested': total_tested,
        'total_survivors': total_survivors,
        'by_G': by_g_s,
    }


def gen_prose(rng: random.Random, length: int) -> list[int]:
    parts = []
    cur = 0
    while cur < length:
        w = rng.choice(WORDS_GEN)
        if parts:
            parts.append(' ')
            cur += 1
        parts.append(w)
        cur += len(w)
    return [CHAR_TO_ID[c] for c in ''.join(parts)[:length]]


def run_calibrations() -> dict:
    """12 planted R3 positives (2 per G) verifying Part A unique key recovery + Part B true-pattern survival."""
    cal_rows = []
    for idx, gname in enumerate(G_NAMES):
        for rep in range(2):
            seed = 104800 + idx * 10 + rep
            rng = random.Random(seed)
            s = STRIDES[rng.randrange(len(STRIDES))]
            a = rng.randrange(1, 83)
            b = rng.randrange(83)
            p0 = [(a * x + b) % 83 for x in range(83)]
            g = build_G(gname, s)

            # Build 9 panels with shared [1:25) on E1/W1/E2 and planted H5 W1[29:57) == E2[34:62)
            pts = {nm: gen_prose(rng, LENGTHS[nm] - 1) for nm in NAMES}
            shared24 = gen_prose(rng, 24)
            for nm in ('E1', 'W1', 'E2'):
                pts[nm][0:24] = shared24[:]
            pts['E2'][33:61] = pts['W1'][28:56][:]

            ct_full = {nm: [HEADERS[nm]] + r3_encrypt_panel(pts[nm], p0, s, g) for nm in NAMES}

            # Part A: recover key using training panels E1..E4 (first 7), then check held-out W4, E5
            train_panels = NAMES[:7]
            res_a = screen_affine_p0(ct_full, panel_order=train_panels)
            expected_key = {'G': gname, 's': s, 'a': a, 'b': b}
            assert res_a['survivors'] == [expected_key], f'Plant {seed} recovery mismatch: {res_a["survivors"]}'
            # Verify 100% held-out decryption on W4, E5
            ok_ho, _ = r3_decrypt_check_fast({nm: ct_full[nm][1:] for nm in NAMES}, a, b, s, invert_perm(g), panel_order=NAMES[7:])
            assert ok_ho

            # Part B: verify true (pat_w1, pat_e2) passes exact H5 embedding
            w1_sl = ct_full['W1'][29:57]
            e2_sl = ct_full['E2'][34:62]
            # Check if deranged; even if random fixed point occurs, verify M = W9 o W4^-1 equals P_E2_34 o P_W1_29^-1!
            rs = rot_perm(s)
            W4 = list(range(83))
            for ch in pts['W1'][24:28]:
                W4 = compose_perm(W4, g if ch == SPACE_ID else rs)
            W9 = list(range(83))
            for ch in pts['E2'][24:33]:
                W9 = compose_perm(W9, g if ch == SPACE_ID else rs)
            M = compose_perm(W9, invert_perm(W4))
            # Verify exact conjugate relation P_25 o M o P_25^-1 maps w1_sl -> e2_sl at EVERY cell!
            p25 = p0[:]
            for ch in pts['W1'][0:24]:
                p25 = compose_perm(p25, g if ch == SPACE_ID else rs)
            p25_inv = invert_perm(p25)
            conj = [p25[M[p25_inv[x]]] for x in range(83)]
            assert all(conj[x] == y for x, y in zip(w1_sl, e2_sl))

            # If H5 slice is deranged, verify can_embed_profile returns True
            deranged_ok = all(x != y for x, y in zip(w1_sl, e2_sl))
            embed_ok = True
            if deranged_ok:
                prof = partial_map_profile(w1_sl, e2_sl)
                embed_ok = can_embed_profile(perm_cycle_lengths(M), prof['cycle_lens'], prof['path_vertex_lens'])
                assert embed_ok

            cal_rows.append({
                'seed': seed,
                'true_key': expected_key,
                'part_a_unique_recovered': True,
                'heldout_w4_e5_exact': True,
                'part_b_conjugate_exact': True,
                'part_b_deranged_embed_checked': deranged_ok,
                'part_b_embed_pass': embed_ok,
            })

    return {'n_plants': len(cal_rows), 'all_pass': True, 'plants': cal_rows}


def main() -> None:
    t0 = time.perf_counter()
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']

    # 1. Calibrations
    cal = run_calibrations()

    # 2. Part A on actual data/corpus.json + 16 global relabeling controls
    part_a_actual = screen_affine_p0(corpus)
    rng_ctrl = random.Random(104850)
    ctrl_survivors = []
    for ci in range(16):
        perm = list(range(83))
        rng_ctrl.shuffle(perm)
        c_corp = {nm: [perm[v] for v in corpus[nm]] for nm in NAMES}
        cr = screen_affine_p0(c_corp)
        ctrl_survivors.append(cr['survivors_count'])

    # 3. Part B: exact H5 profile & arbitrary-P0 short-horizon embedding audit
    h5_prof = partial_map_profile(corpus['W1'][29:57], corpus['E2'][34:62])
    part_b = part_b_h5_horizon_audit(h5_prof)

    # Also record exact H3 and H1 partial-map cycle/path decompositions for reference
    h3_prof = partial_map_profile(corpus['E4'][68:102], corpus['W4'][71:105])
    h1_prof = partial_map_profile(corpus['E2'][39:71], corpus['E2'][74:106])

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1048',
        'schema': 'r3-direct-test-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'calibrations': cal,
        'part_a_affine_p0': {
            'actual': part_a_actual,
            'controls_16_survivor_counts': ctrl_survivors,
        },
        'part_b_arbitrary_p0_h5_horizon': {
            'H5_profile': h5_prof,
            'H3_profile_summary': {'n_edges': h3_prof['n_edges'], 'cycle_lens': h3_prof['cycle_lens'], 'path_vertex_lens': h3_prof['path_vertex_lens']},
            'H1_profile_summary': {'n_edges': h1_prof['n_edges'], 'cycle_lens': h1_prof['cycle_lens'], 'path_vertex_lens': h1_prof['path_vertex_lens']},
            'audit': part_b,
        },
    }

    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(f'N1048 DONE in {elapsed:.2f}s')
    print('Part A actual survivors:', part_a_actual['survivors_count'], 'deepest_fail:', part_a_actual['deepest_failure'])
    print('Part A 16 controls max survivors:', max(ctrl_survivors))
    print('H5 profile:', h5_prof['n_edges'], 'edges, cycles:', h5_prof['cycle_lens'], 'path_verts:', h5_prof['path_vertex_lens'])
    for gname in G_NAMES:
        print(f"  Part B {gname:10s}: {part_b['by_G'][gname]['total_survivors_of_81920']} / 81920")


if __name__ == '__main__':
    main()
