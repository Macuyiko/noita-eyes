"""Independent auditor for N1060 (does NOT import run.py)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
PLAN_PATH = EXP_DIR / 'PLAN.md'
RUN_PATH = EXP_DIR / 'run.py'
RESULT_PATH = EXP_DIR / 'result.json'
ARCHIVE_PATH = EXP_DIR / 'plants_archive.json'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
TRAIN_PANELS = NAMES[:7]
HELDOUT_PANELS = NAMES[7:]
UNIQ_START = {'E1': 0, 'W1': 23, 'E2': 23, 'W2': 1, 'E3': 4, 'W3': 4, 'E4': 8, 'W4': 19, 'E5': 19}


def fsha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def comp(a: list[int], b: list[int]) -> list[int]:
    return [a[b[i]] for i in range(83)]


def ind_literal_r1_dec(ct: dict[str, list[int]], p0: list[int], g0: list[int], g1: list[int], panels: tuple[str, ...]) -> tuple[int, dict[str, list[int]]]:
    """Literal forward-state P_t decryption of R1 (no inverse folding)."""
    seen = set()
    nb = 0
    dec = {}
    for nm in panels:
        P = p0[:]
        w = 0
        arr = []
        prev_u = -1
        for idx, c in enumerate(ct[nm][1:]):
            u = P.index(c)
            arr.append(u)
            if idx > UNIQ_START[nm]:
                seen.add((prev_u, u))
                nb += 1
            prev_u = u
            if u < 4:
                P = comp(P, g0 if w % 2 == 0 else g1)
                w = 0
            else:
                w += 1
        dec[nm] = arr
    return nb - len(seen), dec


def ind_literal_r3_dec(ct: dict[str, list[int]], p0: list[int], s: int, g: list[int], panels: tuple[str, ...]) -> tuple[int, dict[str, list[int]]]:
    """Literal forward-state P_t decryption of R3 (no rot folding)."""
    rs = [(x + s) % 83 for x in range(83)]
    seen = set()
    nb = 0
    dec = {}
    for nm in panels:
        P = p0[:]
        arr = []
        prev_u = -1
        for idx, c in enumerate(ct[nm][1:]):
            u = P.index(c)
            arr.append(u)
            if idx > UNIQ_START[nm]:
                seen.add((prev_u, u))
                nb += 1
            prev_u = u
            P = comp(P, g if u == 0 else rs)
        dec[nm] = arr
    return nb - len(seen), dec


def main() -> None:
    res = json.loads(RESULT_PATH.read_text(encoding='utf-8'))
    plants = json.loads(ARCHIVE_PATH.read_text(encoding='utf-8'))

    assert res['hashes']['plan_md'] == fsha(PLAN_PATH)
    assert res['hashes']['run_py'] == fsha(RUN_PATH)
    assert res['actual_corpus_fits'] == 0
    assert len(plants) == len(res['plants']) == 4

    for pl, rep in zip(plants, res['plants']):
        assert pl['seed'] == rep['seed'] and pl['family'] == rep['family']
        if pl['family'] == 'R1_HOMO83':
            tr_r2, dec_tr = ind_literal_r1_dec(pl['ct'], pl['P0_true'], pl['G0'], pl['G1'], TRAIN_PANELS)
            ho_r2, dec_ho = ind_literal_r1_dec(pl['ct'], pl['P0_true'], pl['G0'], pl['G1'], HELDOUT_PANELS)
            sel_tr_r2, _ = ind_literal_r1_dec(pl['ct'], rep['selected_P0'], pl['G0'], pl['G1'], TRAIN_PANELS)
            sel_ho_r2, sel_dec_ho = ind_literal_r1_dec(pl['ct'], rep['selected_P0'], pl['G0'], pl['G1'], HELDOUT_PANELS)
        else:
            tr_r2, dec_tr = ind_literal_r3_dec(pl['ct'], pl['P0_true'], pl['stride'], pl['G'], TRAIN_PANELS)
            ho_r2, dec_ho = ind_literal_r3_dec(pl['ct'], pl['P0_true'], pl['stride'], pl['G'], HELDOUT_PANELS)
            sel_tr_r2, _ = ind_literal_r3_dec(pl['ct'], rep['selected_P0'], pl['stride'], pl['G'], TRAIN_PANELS)
            sel_ho_r2, sel_dec_ho = ind_literal_r3_dec(pl['ct'], rep['selected_P0'], pl['stride'], pl['G'], HELDOUT_PANELS)

        for nm in TRAIN_PANELS:
            assert dec_tr[nm] == pl['u_true'][nm]
        for nm in HELDOUT_PANELS:
            assert dec_ho[nm] == pl['u_true'][nm]
        assert tr_r2 == rep['true_train_R2'] and ho_r2 == rep['true_heldout_R2']
        assert sel_tr_r2 == rep['selected_train_R2'] and sel_ho_r2 == rep['selected_heldout_R2']

        ho_ex = sum(1 for nm in HELDOUT_PANELS for a, b in zip(sel_dec_ho[nm], pl['u_true'][nm]) if a == b)
        assert ho_ex == rep['heldout_exact_symbols']
        assert sum(1 for a, b in zip(rep['selected_P0'], pl['P0_true']) if a == b) == rep['p0_exact_slot_matches']
        assert rep['gate_pass'] is False

    audit = {
        'experiment_id': 'N1060',
        'status': 'PASS',
        'result_sha256': fsha(RESULT_PATH),
        'archive_sha256': fsha(ARCHIVE_PATH),
        'checker_sha256': fsha(Path(__file__)),
        'checks': {
            'hashes_verified': True,
            'zero_actual_fits_verified': True,
            'all_4_plants_literal_true_and_selected_replay_verified': True,
            'all_4_gate_failures_and_heldout_accuracies_verified': True,
        },
    }
    ap = EXP_DIR / 'audit.json'
    ap.write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print('N1060 INDEPENDENT AUDIT PASS ->', ap)
    print('AuditSHA256=', fsha(ap))
    print('ResultSHA256=', fsha(RESULT_PATH))


if __name__ == '__main__':
    main()
