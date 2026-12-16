"""Independent auditor for N1050 (does NOT import run.py)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'
RUN_PATH = EXP_DIR / 'run.py'
RESULT_PATH = EXP_DIR / 'result.json'

K = 27
STRIDES = list(range(27, 57))
G_NAMES = ('G_SWAP01', 'G_REV27', 'G_REV_TAIL', 'G_FARO82', 'G_MONGEAN', 'G_INV83')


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
    elif gname == 'G_REV27':
        rv = list(range(26, -1, -1)) + list(range(27, 83))
        g = comp(rs, rv)
    elif gname == 'G_REV_TAIL':
        rv = list(range(27)) + list(range(82, 26, -1))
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
    assert len(set(g)) == 83 and 0 not in g[:K] and comp(g, rs) != comp(rs, g)
    return g


def ind_pm_fy(seed: int) -> list[int]:
    a = list(range(83))
    st = seed
    for i in range(82, 0, -1):
        st = (16807 * st) % 2147483647
        j = st % (i + 1)
        a[i], a[j] = a[j], a[i]
    return a


def ind_literal_e1(e1_body: list[int], p0: list[int], s: int, g: list[int]) -> tuple[bool, int, int]:
    """Literal forward-state P_t decryption of E1 body (zero op-folding)."""
    rs = [(x + s) % 83 for x in range(83)]
    P = p0[:]
    for t, c in enumerate(e1_body):
        p = P.index(c)
        if p >= K:
            return False, t + 1, p
        P = comp(P, g if p == 0 else rs)
    return True, len(e1_body), -1


def main() -> None:
    res = json.loads(RESULT_PATH.read_text(encoding='utf-8'))
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    e1 = corpus['E1'][1:]
    c0, c1, c2 = e1[0], e1[1], e1[2]

    # 1. Hashes
    assert res['hashes']['corpus_json'] == fsha(CORPUS_PATH)
    assert res['hashes']['plan_md'] == fsha(PLAN_PATH)
    assert res['hashes']['run_py'] == fsha(RUN_PATH)

    g_map = {(gn, s): ind_G(gn, s) for gn in G_NAMES for s in STRIDES}
    gi_map = {k: inv(v) for k, v in g_map.items()}

    # 2. Independently exhaust ALL 1,225,080 affine-P0 keys on E1 using literal forward-state P_t after t=0,1,2 precheck
    a_invs = [0] + [pow(a, 81, 83) for a in range(1, 83)]
    aff_t0 = []
    for a in range(1, 83):
        ai = a_invs[a]
        for b in range(83):
            p0 = (ai * (c0 - b)) % 83
            if p0 < K:
                aff_t0.append((a, b, p0, (ai * (c1 - b)) % 83, (ai * (c2 - b)) % 83))
    assert len(aff_t0) == res['part_a_affine_k27']['actual']['t0_deck_survivors']

    aff_surv = 0
    aff_max_pos = 0
    for s in STRIDES:
        sn = (83 - s) % 83
        s2n = (2 * sn) % 83
        for a, b, p0, x1, x2 in aff_t0:
            if p0 != 0:
                p1 = (x1 + sn) % 83
                if p1 >= K:
                    continue
                if p1 != 0 and (x2 + s2n) % 83 >= K:
                    continue
            deck = [(a * x + b) % 83 for x in range(83)]
            for gn in G_NAMES:
                if p0 == 0 and gi_map[(gn, s)][x1] >= K:
                    continue
                ok, fp, _ = ind_literal_e1(e1, deck, s, g_map[(gn, s)])
                if ok:
                    aff_surv += 1
                elif fp > aff_max_pos:
                    aff_max_pos = fp
    assert aff_surv == res['part_a_affine_k27']['actual']['survivors_count'] == 0
    assert aff_max_pos == res['part_a_affine_k27']['actual']['deepest_failure']['pos'] == 12

    # 3. Independently exhaust ALL 23,592,600 Park-Miller FY keys on E1 using literal forward-state P_t!
    pm_t0 = []
    for seed in range(1, 65536):
        d = ind_pm_fy(seed)
        i0 = d.index(c0)
        if i0 < K:
            pm_t0.append((seed, 0, i0, d.index(c1), d.index(c2), d))
        i1 = 82 - i0
        if i1 < K:
            dr = d[::-1]
            pm_t0.append((seed, 1, i1, dr.index(c1), dr.index(c2), dr))
    assert len(pm_t0) == res['part_b_pm_fy_k27']['actual']['t0_deck_survivors']

    pm_surv = 0
    pm_max_pos = 0
    for s in STRIDES:
        sn = (83 - s) % 83
        s2n = (2 * sn) % 83
        for seed, orient, p0, x1, x2, deck in pm_t0:
            if p0 != 0:
                p1 = (x1 + sn) % 83
                if p1 >= K:
                    continue
                if p1 != 0 and (x2 + s2n) % 83 >= K:
                    continue
            for gn in G_NAMES:
                if p0 == 0 and gi_map[(gn, s)][x1] >= K:
                    continue
                ok, fp, _ = ind_literal_e1(e1, deck, s, g_map[(gn, s)])
                if ok:
                    pm_surv += 1
                elif fp > pm_max_pos:
                    pm_max_pos = fp
    assert pm_surv == res['part_b_pm_fy_k27']['actual']['survivors_count'] == 0
    assert pm_max_pos == res['part_b_pm_fy_k27']['actual']['deepest_failure']['pos'] == 15

    # 4. Verify exact deepest-failure certificates literally
    dfa = res['part_a_affine_k27']['actual']['deepest_failure']
    oka, fpa, bpa = ind_literal_e1(e1, [(dfa['a'] * x + dfa['b']) % 83 for x in range(83)], dfa['s'], g_map[(dfa['G'], dfa['s'])])
    assert not oka and fpa == dfa['pos'] and bpa == dfa['bad_p']

    dfb = res['part_b_pm_fy_k27']['actual']['deepest_failure']
    db = ind_pm_fy(dfb['seed'])
    p0b = db if dfb['orient'] == 0 else db[::-1]
    okb, fpb, bpb = ind_literal_e1(e1, p0b, dfb['s'], g_map[(dfb['G'], dfb['s'])])
    assert not okb and fpb == dfb['pos'] and bpb == dfb['bad_p']

    audit = {
        'experiment_id': 'N1050',
        'status': 'PASS',
        'result_sha256': fsha(RESULT_PATH),
        'checker_sha256': fsha(Path(__file__)),
        'part_a_literal_survivors': aff_surv,
        'part_a_t0_decks': len(aff_t0),
        'part_b_literal_survivors': pm_surv,
        'part_b_t0_decks': len(pm_t0),
        'checks': {
            'hashes_verified': True,
            'all_1225080_affine_keys_literally_refuted_on_E1': True,
            'all_23592600_pm_fy_keys_literally_refuted_on_E1': True,
            'both_deepest_failure_certificates_verified': True,
        },
    }
    ap = EXP_DIR / 'audit.json'
    ap.write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print('N1050 INDEPENDENT AUDIT PASS ->', ap)
    print('AuditSHA256=', fsha(ap))
    print('ResultSHA256=', fsha(RESULT_PATH))


if __name__ == '__main__':
    main()
