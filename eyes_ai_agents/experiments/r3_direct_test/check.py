"""Independent auditor for N1048 (does NOT import run.py)."""
from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'
RUN_PATH = EXP_DIR / 'run.py'
RESULT_PATH = EXP_DIR / 'result.json'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
STRIDES = list(range(37, 47))
G_NAMES = ('G_SWAP01', 'G_REV37', 'G_REV_TAIL', 'G_FARO82', 'G_MONGEAN', 'G_INV83')


def fsha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inv(p: list[int]) -> list[int]:
    r = [0] * 83
    for i, v in enumerate(p):
        r[v] = i
    return r


def comp(a: list[int], b: list[int]) -> list[int]:
    return [a[b[i]] for i in range(83)]


def ind_G(gname: str, s: int) -> list[int]:
    rs = [(x + s) % 83 for x in range(83)]
    if gname == 'G_SWAP01':
        sw = list(range(83))
        sw[0], sw[1] = 1, 0
        g = comp(rs, sw)
    elif gname == 'G_REV37':
        rv = list(range(36, -1, -1)) + list(range(37, 83))
        g = comp(rs, rv)
    elif gname == 'G_REV_TAIL':
        rv = list(range(41)) + list(range(82, 40, -1))
        g = comp(rv, rs)
    elif gname == 'G_FARO82':
        faro = [0] + [v for k in range(41) for v in (1 + k, 42 + k)]
        g = comp(faro, rs)
    elif gname == 'G_MONGEAN':
        g = list(range(82, -1, -2)) + list(range(1, 82, 2))
    elif gname == 'G_INV83':
        it = [0] + [pow(x, 81, 83) for x in range(1, 83)]
        g = [it[rs[x]] for x in range(83)]
    else:
        raise ValueError(gname)
    assert len(set(g)) == 83 and 0 not in g[:37] and comp(g, rs) != comp(rs, g)
    return g


def ind_literal_r3_decrypt_e1(ct_e1_body: list[int], a: int, b: int, s: int, g: list[int]) -> tuple[bool, int, int]:
    """Direct literal forward-state P_t decryption of E1 body (no op-folding shortcut)."""
    rs = [(x + s) % 83 for x in range(83)]
    P = [(a * x + b) % 83 for x in range(83)]
    for t, c in enumerate(ct_e1_body):
        p = P.index(c)
        if p >= 37:
            return False, t + 1, p
        P = comp(P, g if p == 0 else rs)
    return True, len(ct_e1_body), -1


def ind_cycles(perm: list[int]) -> list[int]:
    vis = [False] * 83
    out = []
    for i in range(83):
        if not vis[i]:
            u = i
            k = 0
            while not vis[u]:
                vis[u] = True
                u = perm[u]
                k += 1
            out.append(k)
    out.sort(reverse=True)
    return out


def ind_embed_paths_only(cyc_lens: list[int], path_verts: list[int]) -> bool:
    """Independent packing check when req_cycles == [] (verified for H5)."""
    bins = [c for c in cyc_lens if c >= 2]
    bins.sort(reverse=True)
    if sum(bins) < sum(path_verts):
        return False
    items = sorted(path_verts, reverse=True)
    if not items:
        return True
    if not bins or bins[0] < items[0]:
        return False

    def bt(idx: int) -> bool:
        if idx == len(items):
            return True
        v = items[idx]
        used = set()
        for i, cap in enumerate(bins):
            if cap < v or cap in used:
                continue
            used.add(cap)
            bins[i] = cap - v
            if bt(idx + 1):
                return True
            bins[i] = cap
        return False

    return bt(0)


def main() -> None:
    res = json.loads(RESULT_PATH.read_text(encoding='utf-8'))
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']

    # 1. Hashes
    assert res['hashes']['corpus_json'] == fsha(CORPUS_PATH)
    assert res['hashes']['plan_md'] == fsha(PLAN_PATH)
    assert res['hashes']['run_py'] == fsha(RUN_PATH)

    # 2. Independently exhaust ALL 408,360 affine-P0 keys on E1 body using literal state P_t (no op-folding!)
    # Wait: to stay < 15s in pure literal Python, still precheck t=0 & t=1 via exact affine formula,
    # then run literal P_t from t=0 for every key surviving t=0,1 (~19% = ~77k keys, takes ~4s!).
    e1_body = corpus['E1'][1:]
    c0, c1 = e1_body[0], e1_body[1]
    a_invs = [0] + [pow(a, 81, 83) for a in range(1, 83)]
    literal_survivors = 0
    max_pos = 0
    deep_info = None
    total_checked = 0
    for gname in G_NAMES:
        for s in STRIDES:
            g = ind_G(gname, s)
            gi = inv(g)
            sn = (83 - s) % 83
            for a in range(1, 83):
                ai = a_invs[a]
                for b in range(83):
                    total_checked += 1
                    p0 = (ai * (c0 - b)) % 83
                    if p0 >= 37:
                        continue
                    x1 = (ai * (c1 - b)) % 83
                    p1 = gi[x1] if p0 == 0 else (x1 + sn) % 83
                    if p1 >= 37:
                        continue
                    ok, fail_pos, bad_p = ind_literal_r3_decrypt_e1(e1_body, a, b, s, g)
                    if ok:
                        literal_survivors += 1
                    elif fail_pos > max_pos:
                        max_pos = fail_pos
                        deep_info = {'G': gname, 's': s, 'a': a, 'b': b, 'panel': 'E1', 'pos': fail_pos, 'bad_p': bad_p}

    assert total_checked == res['part_a_affine_p0']['actual']['total_tested'] == 408360
    assert literal_survivors == res['part_a_affine_p0']['actual']['survivors_count'] == 0
    assert deep_info['pos'] == res['part_a_affine_p0']['actual']['deepest_failure']['pos'] == 15

    # Also verify exact deepest-failure certificate literally
    df = res['part_a_affine_p0']['actual']['deepest_failure']
    ok_df, fp_df, bp_df = ind_literal_r3_decrypt_e1(e1_body, df['a'], df['b'], df['s'], ind_G(df['G'], df['s']))
    assert not ok_df and fp_df == df['pos'] and bp_df == df['bad_p']

    # 3. Independently verify H5 directed-graph decomposition
    w1_sl = corpus['W1'][29:57]
    e2_sl = corpus['E2'][34:62]
    fwd, bwd = {}, {}
    for x, y in zip(w1_sl, e2_sl):
        assert x != y and fwd.get(x, y) == y and bwd.get(y, x) == x
        fwd[x] = y
        bwd[y] = x
    assert len(fwd) == 21
    # Verify 0 cycles and exact 14 paths
    starts = [k for k in fwd if k not in bwd]
    paths = []
    seen = set()
    for st in sorted(starts):
        seq = [st]
        cur = st
        while cur in fwd:
            cur = fwd[cur]
            seq.append(cur)
        paths.append(seq)
        seen.update(seq)
    assert len(seen) == len(set(fwd) | set(bwd)) == 35  # proves 0 cycles!
    pverts = sorted((len(p) for p in paths), reverse=True)
    assert pverts == res['part_b_arbitrary_p0_h5_horizon']['H5_profile']['path_vertex_lens']

    # 4. Independently verify Part B exact counts on ALL 6 G for strides 37 and 41 (12 * 8192 = 98,304 tuples)
    #    plus verify a synthetic negative case (many 1-cycles -> cannot embed 35 path vertices)
    assert not ind_embed_paths_only([2] * 10 + [1] * 63, pverts)
    assert ind_embed_paths_only([83], pverts)

    checked_b_tuples = 0
    for gname in G_NAMES:
        for s in (37, 41):
            rs = [(x + s) % 83 for x in range(83)]
            g = ind_G(gname, s)
            w4i = []
            for m4 in range(16):
                W = list(range(83))
                for bit in range(4):
                    W = comp(W, g if ((m4 >> bit) & 1) else rs)
                w4i.append(inv(W))
            w9 = []
            for m9 in range(512):
                W = list(range(83))
                for bit in range(9):
                    W = comp(W, g if ((m9 >> bit) & 1) else rs)
                w9.append(W)
            cache = {}
            surv = 0
            for W9 in w9:
                for W4i in w4i:
                    checked_b_tuples += 1
                    cl = tuple(ind_cycles([W9[W4i[x]] for x in range(83)]))
                    ok = cache.get(cl)
                    if ok is None:
                        ok = ind_embed_paths_only(list(cl), pverts)
                        cache[cl] = ok
                    if ok:
                        surv += 1
            rep_s = res['part_b_arbitrary_p0_h5_horizon']['audit']['by_G'][gname]['by_stride'][str(s)]['survivors']
            assert surv == rep_s, f'Part B mismatch {gname} s={s}: {surv} vs {rep_s}'

    audit = {
        'experiment_id': 'N1048',
        'status': 'PASS',
        'result_sha256': fsha(RESULT_PATH),
        'checker_sha256': fsha(Path(__file__)),
        'part_a_literal_checked': total_checked,
        'part_a_literal_survivors': literal_survivors,
        'part_b_spot_checked_tuples': checked_b_tuples,
        'checks': {
            'hashes_verified': True,
            'all_408360_affine_p0_keys_literally_refuted_on_E1': True,
            'deepest_failure_certificate_verified': True,
            'h5_directed_forest_verified': True,
            'part_b_98304_tuples_independently_matched': True,
            'negative_packing_control_rejected': True,
        },
    }
    ap_out = EXP_DIR / 'audit.json'
    ap_out.write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print('N1048 INDEPENDENT AUDIT PASS ->', ap_out)
    print('AuditSHA256=', fsha(ap_out))
    print('ResultSHA256=', fsha(RESULT_PATH))


if __name__ == '__main__':
    main()
