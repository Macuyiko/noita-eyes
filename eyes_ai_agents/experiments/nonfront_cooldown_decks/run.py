import hashlib
import importlib.util
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N771_HELPER = ROOT / 'experiments/epoch_resync_profile/run.py'

spec = importlib.util.spec_from_file_location('n771_mod', N771_HELPER)
M1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M1)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encrypt_G3c(pt_dict, rng, mode, cooldown_k):
    _, slot_pools = M1.build_homophone_pools(rng)
    init_deck = list(range(83))
    rng.shuffle(init_deck)
    ct = {}
    for name, seq in pt_dict.items():
        deck = list(init_deck)
        out = [rng.randrange(83)]
        for t in range(1, len(seq)):
            ch = seq[t]
            slots = slot_pools[ch]
            recent = set(out[-cooldown_k:])
            sl = next((s for s in slots if deck[s] not in recent), None)
            if sl is None:
                sl = next((s for s in slots if deck[s] != out[-1]), slots[0])
            out.append(deck[sl])
            p0 = slots[0]
            if mode == 'MTB':
                card = deck.pop(p0)
                deck.append(card)
            elif mode == 'SWAP_LAST':
                deck[p0], deck[-1] = deck[-1], deck[p0]
            elif mode == 'ROT1_SWAP':
                deck = deck[1:] + deck[:1]
                deck[0], deck[p0] = deck[p0], deck[0]
            else:
                raise ValueError(mode)
        ct[name] = out
    return ct


def main():
    t0 = time.monotonic()
    seeds = list(range(774000, 774016))
    configs = {}
    for mode in ('MTB', 'SWAP_LAST', 'ROT1_SWAP'):
        for k in (1, 2):
            rows = []
            for seed in seeds:
                rng = random.Random(seed)
                pt = M1.make_synthetic_plaintext(rng)
                ct = encrypt_G3c(pt, rng, mode=mode, cooldown_k=k)
                lc = M1.lag_counts(ct, max_lag=4)
                ic = M1.sliding_ic(ct, win=34)
                rm = M1.max_deranged_R(ct)
                rr, rc = M1.resync_cells(ct, min_run=3)
                rows.append({
                    'seed': seed,
                    'lag1': lc[1], 'lag2': lc[2], 'lag3': lc[3], 'lag4': lc[4],
                    'mean_ic_34': ic['mean'],
                    'max_R': rm['R'], 'max_L': rm['length'], 'max_w': rm['witness'],
                    'resync_runs': rr, 'resync_cells': rc,
                })
            key = f'{mode}_k{k}'
            configs[key] = {
                'samples': rows,
                'median_lag1': sorted(r['lag1'] for r in rows)[len(rows) // 2],
                'median_lag2': sorted(r['lag2'] for r in rows)[len(rows) // 2],
                'median_lag3': sorted(r['lag3'] for r in rows)[len(rows) // 2],
                'median_lag4': sorted(r['lag4'] for r in rows)[len(rows) // 2],
                'lag2_range': [min(r['lag2'] for r in rows), max(r['lag2'] for r in rows)],
                'lag3_range': [min(r['lag3'] for r in rows), max(r['lag3'] for r in rows)],
                'lag4_range': [min(r['lag4'] for r in rows), max(r['lag4'] for r in rows)],
                'mean_ic_34': round(sum(r['mean_ic_34'] for r in rows) / len(rows), 6),
                'max_R_range': [min(r['max_R'] for r in rows), max(r['max_R'] for r in rows)],
                'count_R_ge_7': sum(1 for r in rows if r['max_R'] >= 7),
                'resync_cells_range': [min(r['resync_cells'] for r in rows), max(r['resync_cells'] for r in rows)],
            }

    result = {
        'schema': 'n774-nonfront-cooldown-decks-v1',
        'configs': configs,
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'n771_helper': sha(N771_HELPER),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    summary = {
        k: {f: v2 for f, v2 in v.items() if f != 'samples'}
        for k, v in configs.items()
    }
    summary['seconds'] = result['seconds']
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
