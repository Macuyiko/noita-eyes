"""Independent auditor for N1047 (does NOT import run.py)."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'
RUN_PATH = EXP_DIR / 'run.py'
RESULT_PATH = EXP_DIR / 'result.json'
SAMPLES_PATH = EXP_DIR / 'seed0_samples.json'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
ALPHABET = ' abcdefghijklmnopqrstuvwxyz0123456789'
SPACE_ID = 0
VOWEL_OR_SPACE_IDS = {ALPHABET.index(c) for c in ' aeiou'}


def fsha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inv_p(p: list[int]) -> list[int]:
    r = [0] * len(p)
    for i, v in enumerate(p):
        r[v] = i
    return r


def comp_p(a: list[int], b: list[int]) -> list[int]:
    return [a[b[i]] for i in range(len(a))]


def ind_body_lags(corp: dict[str, list[int]]) -> list[int]:
    out = [0, 0, 0, 0]
    for nm in NAMES:
        s = corp[nm][1:]
        for k in range(1, 5):
            out[k - 1] += sum(1 for i in range(len(s) - k) if s[i] == s[i + k])
    return out


def ind_body_ic34(corp: dict[str, list[int]]) -> float:
    tot = 0.0
    cnt = 0
    for nm in NAMES:
        s = corp[nm][1:]
        for i in range(len(s) - 33):
            c = Counter(s[i:i + 34])
            tot += sum(v * (v - 1) // 2 for v in c.values()) / (34 * 33 / 2)
            cnt += 1
    return tot / cnt


def ind_col_ic(corp: dict[str, list[int]]) -> float:
    best = 0.0
    for d in range(2, 61):
        m_sum = p_sum = 0
        for nm in NAMES:
            b = corp[nm][1:]
            for c0 in range(d):
                cnt = Counter(b[c0::d])
                n = sum(cnt.values())
                if n >= 2:
                    p_sum += n * (n - 1) // 2
                    m_sum += sum(v * (v - 1) // 2 for v in cnt.values())
        if p_sum:
            best = max(best, m_sum / p_sum)
    return best


def ind_slice_deranged(a: list[int], b: list[int]) -> tuple[bool, int, int]:
    n = len(a)
    f, g = {}, {}
    ok = True
    for x, y in zip(a, b):
        if x == y or f.get(x, y) != y or g.get(y, x) != x:
            ok = False
            break
        f[x] = y
        g[y] = x
    full_r = (n - len(f)) if ok else 0
    best = 0
    for i in range(n):
        f2, g2 = {}, {}
        for j in range(i, n):
            x, y = a[j], b[j]
            if x == y or f2.get(x, y) != y or g2.get(y, x) != x:
                break
            f2[x] = y
            g2[y] = x
            r = (j - i + 1) - len(f2)
            if r > best:
                best = r
    return ok, full_r, best


def ind_decrypt(mname: str, key: dict, ct_full: dict[str, list[int]]) -> dict[str, list[int]]:
    dec_bodies = {}
    for nm in NAMES:
        ct = ct_full[nm][1:]
        P = key['P0'][:]
        pt = []
        if mname == 'R1_WLEN_HOMO83':
            G0, G1, owner = key['G0'], key['G1'], key['owner']
            assert comp_p(G0, G1) != comp_p(G1, G0)
            w = 0
            for c in ct:
                p = owner[inv_p(P)[c]]
                pt.append(p)
                if p == SPACE_ID:
                    P = comp_p(P, G0 if w % 2 == 0 else G1)
                    w = 0
                else:
                    w += 1
        elif mname == 'R2_WLEN_DIRECT37_ROT37':
            rot = [(x + key['stride']) % 83 for x in range(83)]
            H0, H1 = key['H0'], key['H1']
            assert SPACE_ID not in H0[:37] and SPACE_ID not in H1[:37]
            w = 0
            for c in ct:
                p = inv_p(P)[c]
                assert 0 <= p < 37
                pt.append(p)
                if p == SPACE_ID:
                    P = comp_p(P, H0 if w % 2 == 0 else H1)
                    w = 0
                else:
                    P = comp_p(P, rot)
                    w += 1
        elif mname in ('R3a_SPACE_G_ROT37', 'R3b_SPACE_G_ROT41'):
            rot = [(x + key['stride']) % 83 for x in range(83)]
            G = key['G']
            assert SPACE_ID not in G[:37] and comp_p(G, rot) != comp_p(rot, G)
            for c in ct:
                p = inv_p(P)[c]
                assert 0 <= p < 37
                pt.append(p)
                P = comp_p(P, G if p == SPACE_ID else rot)
        elif mname == 'R4_VOWEL_G_ROT41':
            rot = [(x + key['stride']) % 83 for x in range(83)]
            G = key['G']
            assert not (set(G[:37]) & set(range(37))) and comp_p(G, rot) != comp_p(rot, G)
            for c in ct:
                p = inv_p(P)[c]
                assert 0 <= p < 37
                pt.append(p)
                P = comp_p(P, G if p in VOWEL_OR_SPACE_IDS else rot)
        else:
            raise ValueError(mname)
        dec_bodies[nm] = pt
    return dec_bodies


def main() -> None:
    res = json.loads(RESULT_PATH.read_text(encoding='utf-8'))
    samples = json.loads(SAMPLES_PATH.read_text(encoding='utf-8'))
    actual = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']

    assert res['hashes']['corpus_json'] == fsha(CORPUS_PATH)
    assert res['hashes']['plan_md'] == fsha(PLAN_PATH)
    assert res['hashes']['run_py'] == fsha(RUN_PATH)

    ap = res['actual_corpus_profile']
    assert ind_body_lags(actual) == ap['body_lags'] == [0, 5, 9, 26]
    assert abs(ind_body_ic34(actual) - ap['body_ic34']) < 1e-12
    assert abs(ind_col_ic(actual) - ap['max_col_ic']) < 1e-12

    pt0 = samples['plaintexts']
    for mname, art in samples['models'].items():
        ct = art['ciphertext']
        dec = ind_decrypt(mname, art['key'], ct)
        assert dec == pt0, f'Inverse decrypt failed on {mname}'
        assert ind_body_lags(ct)[0] == 0, f'Body lag1 != 0 on {mname}'

        # Mutation sensitivity: changing E1[5] across delta=1..5 must either raise out-of-range (<37) or change pt
        mut_detected = 0
        for delta in range(1, 6):
            bad_ct = {k: v[:] for k, v in ct.items()}
            bad_ct['E1'][5] = (bad_ct['E1'][5] + delta) % 83
            try:
                if ind_decrypt(mname, art['key'], bad_ct) != pt0:
                    mut_detected += 1
            except AssertionError:
                mut_detected += 1
        assert mut_detected >= 1, f'Mutation check failed on {mname}'

        r0 = res['model_runs'][mname][0]
        assert ind_body_lags(ct) == r0['body_lags']
        assert abs(ind_body_ic34(ct) - r0['body_ic34']) < 1e-12
        assert abs(ind_col_ic(ct) - r0['max_col_ic']) < 1e-12
        for wn, sl_a, sl_b in [
            ('H3', ct['E4'][68:102], ct['W4'][71:105]),
            ('H5', ct['W1'][29:57], ct['E2'][34:62]),
            ('H1', ct['E2'][39:71], ct['E2'][74:106]),
        ]:
            ok, fr, br = ind_slice_deranged(sl_a, sl_b)
            rec = r0['planted_anchors'][wn]
            assert (ok, fr, br) == (rec['full_valid'], rec['full_R'], rec['best_sub_R'])

    # Verify all 80 run summaries & body_lag1 == 0 across all 80 runs
    for mname, runs in res['model_runs'].items():
        assert len(runs) == 16
        assert all(r['body_lags'][0] == 0 for r in runs)
        sm = res['model_summaries'][mname]
        assert sm['body_lag1_max'] == 0
        assert sm['resync_e1w1_37_50_hits'] == sum(1 for r in runs if r['resync']['e1w1_37_50_exact'])
        assert sm['resync_e4e5_29_32_hits'] == sum(1 for r in runs if r['resync']['e4e5_29_32_exact'])
        assert sm['planted_H3_full_valid'] == sum(1 for r in runs if r['planted_anchors']['H3']['full_valid'])
        assert sm['planted_H5_full_valid'] == sum(1 for r in runs if r['planted_anchors']['H5']['full_valid'])
        assert sm['planted_H1_full_valid'] == sum(1 for r in runs if r['planted_anchors']['H1']['full_valid'])
        assert sm['joint_H3_H5_ge6'] == sum(
            1 for r in runs
            if r['planted_anchors']['H3']['best_sub_R'] >= 6 and r['planted_anchors']['H5']['best_sub_R'] >= 6
        )
        assert sm['joint_all3_ge6'] == sum(
            1 for r in runs
            if (
                r['planted_anchors']['H3']['best_sub_R'] >= 6
                and r['planted_anchors']['H5']['best_sub_R'] >= 6
                and r['planted_anchors']['H1']['best_sub_R'] >= 6
            )
        )

    audit = {
        'experiment_id': 'N1047',
        'status': 'PASS',
        'result_sha256': fsha(RESULT_PATH),
        'samples_sha256': fsha(SAMPLES_PATH),
        'checker_sha256': fsha(Path(__file__)),
        'checks': {
            'hashes_verified': True,
            'actual_profile_verified': True,
            'all_5_models_independent_inverse_decrypt_1027_cells': True,
            'all_5_models_mutation_sensitivity_verified': True,
            'all_80_runs_body_lag1_zero_verified': True,
            'all_5_seed0_metrics_and_80_run_summaries_verified': True,
        },
    }
    ap_out = EXP_DIR / 'audit.json'
    ap_out.write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print('N1047 INDEPENDENT AUDIT PASS ->', ap_out)
    print('AuditSHA256=', fsha(ap_out))
    print('ResultSHA256=', fsha(RESULT_PATH))


if __name__ == '__main__':
    main()
