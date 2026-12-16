"""Independent auditor for N1046 (does NOT import run.py)."""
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
SPACE_ID = 0


def fsha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inv_p(p: list[int]) -> list[int]:
    r = [0] * len(p)
    for i, v in enumerate(p):
        r[v] = i
    return r


def comp_p(a: list[int], b: list[int]) -> list[int]:
    return [a[b[i]] for i in range(len(a))]


def ind_lags(corp: dict[str, list[int]], body_only: bool = False) -> list[int]:
    out = [0, 0, 0, 0]
    for nm in NAMES:
        s = corp[nm][1:] if body_only else corp[nm]
        for k in range(1, 5):
            out[k - 1] += sum(1 for i in range(len(s) - k) if s[i] == s[i + k])
    return out


def ind_ic34(corp: dict[str, list[int]]) -> float:
    tot = 0.0
    cnt = 0
    for nm in NAMES:
        s = corp[nm]
        for i in range(len(s) - 33):
            c = Counter(s[i:i + 34])
            tot += sum(v * (v - 1) // 2 for v in c.values()) / (34 * 33 / 2)
            cnt += 1
    return tot / cnt


def ind_col_ic(corp: dict[str, list[int]]) -> float:
    best = 0.0
    for d in range(2, 61):
        m_sum = 0
        p_sum = 0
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
    # Full check
    f, g = {}, {}
    ok = True
    for x, y in zip(a, b):
        if x == y or f.get(x, y) != y or g.get(y, x) != x:
            ok = False
            break
        f[x] = y
        g[y] = x
    full_r = (n - len(f)) if ok else 0
    # Independent O(n^2) exact best subwindow deranged R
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


def ind_decrypt_model(mname: str, key: dict, ct_full: dict[str, list[int]]) -> dict[str, list[int]]:
    """Completely independent inverse decryption for all 8 models."""
    owner = key['owner']
    dec_bodies = {}
    for nm in NAMES:
        ct = ct_full[nm][1:]
        if mname in ('M1a_ENIGMA_NO_FB', 'M1b_ENIGMA_SKIP'):
            R1, R1i = key['R1'], inv_p(key['R1'])
            R2, R2i = key['R2'], inv_p(key['R2'])
            Ref = key['Ref']
            # Verify Ref is an involution with exactly 1 fixed point
            assert all(Ref[Ref[x]] == x for x in range(83))
            assert sum(1 for x in range(83) if Ref[x] == x) == 1
            pt = []
            for t, c in enumerate(ct):
                p1, p2 = t % 83, (t // 19) % 83
                y = (R1[(c + p1) % 83] - p1) % 83
                y = (R2[(y + p2) % 83] - p2) % 83
                y = Ref[y]
                y = (R2i[(y + p2) % 83] - p2) % 83
                y = (R1i[(y + p1) % 83] - p1) % 83
                pt.append(owner[y])
            dec_bodies[nm] = pt
        elif mname == 'M2_RC4_MOD83':
            # Re-derive RC4 keystream independently from raw_k
            raw_k = key['raw_k']
            S = list(range(83))
            j = 0
            for i in range(83):
                j = (j + S[i] + raw_k[i % len(raw_k)]) % 83
                S[i], S[j] = S[j], S[i]
            ks = []
            i = j = 0
            for _ in range(len(ct)):
                i = (i + 1) % 83
                j = (j + S[i]) % 83
                S[i], S[j] = S[j], S[i]
                ks.append(S[(S[i] + S[j]) % 83])
            assert ks == key['ks'][:len(ct)]
            dec_bodies[nm] = [owner[(c - ks[t]) % 83] for t, c in enumerate(ct)]
        elif mname in ('M3a_TRIG_RIGHT_WPOS', 'M3b_TRIG_RIGHT_RR'):
            P = key['P0'][:]
            G0, G1 = key['G0'], key['G1']
            assert comp_p(G0, G1) != comp_p(G1, G0)
            prev_p = 0
            pt = []
            for c in ct:
                u = inv_p(P)[c]
                p = owner[u]
                pt.append(p)
                if p == SPACE_ID:
                    P = comp_p(P, G0 if prev_p % 2 == 0 else G1)
                prev_p = p
            dec_bodies[nm] = pt
        elif mname == 'M4a_FINITE_MEM_SBOX':
            S_inv = inv_p(key['S'])
            d2, d1 = 0, 0
            pt = []
            for c in ct:
                u = (S_inv[c] - (37 * d2 + d1)) % 83
                p = owner[u]
                pt.append(p)
                d2, d1 = d1, p
            dec_bodies[nm] = pt
        elif mname == 'M5_FEISTEL_PAIR':
            F1, F2, F3 = key['F1'], key['F2'], key['F3']
            St_inv = inv_p(key['Stail'])
            pt = []
            n = len(ct)
            for k in range(0, n - 1, 2):
                blk = k // 2
                L, R = ct[k], ct[k + 1]
                L, R = (R - F3[(L + 3 * blk + 19) % 83]) % 83, L
                L, R = (R - F2[(L + 2 * blk + 7) % 83]) % 83, L
                L, R = (R - F1[(L + blk) % 83]) % 83, L
                pt.extend((owner[L], owner[R]))
            if n % 2 == 1:
                pt.append(owner[(St_inv[ct[-1]] - n) % 83])
            dec_bodies[nm] = pt
        elif mname == 'M6_POS_NONABELIAN_STEP':
            P = key['P0'][:]
            G0, G1, sched = key['G0'], key['G1'], key['sched']
            pt = []
            for t, c in enumerate(ct):
                u = inv_p(P)[c]
                pt.append(owner[u])
                if sched[t] == 0:
                    P = comp_p(P, G0)
                elif sched[t] == 1:
                    P = comp_p(P, G1)
            dec_bodies[nm] = pt
        else:
            raise ValueError(mname)
    return dec_bodies


def main() -> None:
    res = json.loads(RESULT_PATH.read_text(encoding='utf-8'))
    samples = json.loads(SAMPLES_PATH.read_text(encoding='utf-8'))
    actual = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']

    # 1. Hashes
    assert res['hashes']['corpus_json'] == fsha(CORPUS_PATH)
    assert res['hashes']['plan_md'] == fsha(PLAN_PATH)
    assert res['hashes']['run_py'] == fsha(RUN_PATH)

    # 2. Independently verify actual_corpus_profile
    ap = res['actual_corpus_profile']
    assert ind_lags(actual, False) == ap['lags'] == [0, 5, 9, 26]
    assert abs(ind_ic34(actual) - ap['ic34']) < 1e-12
    assert abs(ind_col_ic(actual) - ap['max_col_ic']) < 1e-12
    for wn, sl_a, sl_b in [
        ('H3', actual['E4'][68:102], actual['W4'][71:105]),
        ('H5', actual['W1'][29:57], actual['E2'][34:62]),
        ('H1', actual['E2'][39:71], actual['E2'][74:106]),
    ]:
        ok, fr, br = ind_slice_deranged(sl_a, sl_b)
        assert (ok, fr, br) == (ap['planted_anchors'][wn]['full_valid'], ap['planted_anchors'][wn]['full_R'], ap['planted_anchors'][wn]['best_sub_R'])

    # 3. Independently verify ALL 8 seed-0 sample models:
    #    - 100% exact inverse decryption across all 1,027 body cells
    #    - exact body-only lag1 == 0 for M1b..M6
    #    - exact metric agreement with result.json seed-0 run
    pt0 = samples['plaintexts']
    body_lag1_by_model = {}
    for mname, art in samples['models'].items():
        ct = art['ciphertext']
        dec = ind_decrypt_model(mname, art['key'], ct)
        assert dec == pt0, f'Independent inverse decryption failed for {mname}'
        # Also verify negative mutation: max pool size is 4, so among delta=1..5 at least one MUST change decoded plaintext
        mut_breaks = 0
        for delta in range(1, 6):
            bad_ct = {k: v[:] for k, v in ct.items()}
            bad_ct['E1'][5] = (bad_ct['E1'][5] + delta) % 83
            if ind_decrypt_model(mname, art['key'], bad_ct) != pt0:
                mut_breaks += 1
        assert mut_breaks >= 1, f'Mutation test failed for {mname}'

        # Check body-only lag1
        blags = ind_lags(ct, body_only=True)
        body_lag1_by_model[mname] = blags[0]
        if mname != 'M1a_ENIGMA_NO_FB':
            assert blags[0] == 0, f'Expected body lag1=0 on {mname}, got {blags[0]}'

        # Verify seed-0 run metrics match result.json
        r0 = res['model_runs'][mname][0]
        assert r0['seed'] == samples['seed']
        assert ind_lags(ct, False) == r0['lags']
        assert abs(ind_ic34(ct) - r0['ic34']) < 1e-12
        assert abs(ind_col_ic(ct) - r0['max_col_ic']) < 1e-12
        for wn, sl_a, sl_b in [
            ('H3', ct['E4'][68:102], ct['W4'][71:105]),
            ('H5', ct['W1'][29:57], ct['E2'][34:62]),
            ('H1', ct['E2'][39:71], ct['E2'][74:106]),
        ]:
            ok, fr, br = ind_slice_deranged(sl_a, sl_b)
            rec = r0['planted_anchors'][wn]
            assert (ok, fr, br) == (rec['full_valid'], rec['full_R'], rec['best_sub_R'])

    # 4. Independently verify summary aggregation from model_runs for all 8 models
    for mname, runs in res['model_runs'].items():
        assert len(runs) == 16
        sm = res['model_summaries'][mname]
        assert sm['resync_e1w1_37_50_hits'] == sum(1 for r in runs if r['resync']['e1w1_37_50_exact'])
        assert sm['resync_e4e5_29_32_hits'] == sum(1 for r in runs if r['resync']['e4e5_29_32_exact'])
        assert sm['planted_H3_full_valid'] == sum(1 for r in runs if r['planted_anchors']['H3']['full_valid'])
        assert sm['planted_H5_full_valid'] == sum(1 for r in runs if r['planted_anchors']['H5']['full_valid'])
        assert sm['planted_H1_full_valid'] == sum(1 for r in runs if r['planted_anchors']['H1']['full_valid'])
        assert sm['joint_H3_H5_ge6'] == sum(
            1 for r in runs
            if r['planted_anchors']['H3']['best_sub_R'] >= 6 and r['planted_anchors']['H5']['best_sub_R'] >= 6
        )

    audit = {
        'experiment_id': 'N1046',
        'status': 'PASS',
        'result_sha256': fsha(RESULT_PATH),
        'samples_sha256': fsha(SAMPLES_PATH),
        'checker_sha256': fsha(Path(__file__)),
        'seed0_body_only_lag1': body_lag1_by_model,
        'checks': {
            'hashes_verified': True,
            'actual_profile_verified': True,
            'all_8_models_independent_inverse_decrypt_1027_cells': True,
            'all_8_models_mutation_sensitivity_verified': True,
            'all_7_anti_double_models_body_lag1_zero_verified': True,
            'all_8_seed0_metrics_and_128_run_summaries_verified': True,
        },
    }
    ap_out = EXP_DIR / 'audit.json'
    ap_out.write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print('N1046 INDEPENDENT AUDIT PASS ->', ap_out)
    print('AuditSHA256=', fsha(ap_out))
    print('ResultSHA256=', fsha(RESULT_PATH))


if __name__ == '__main__':
    main()
