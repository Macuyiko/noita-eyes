import hashlib
import importlib.util
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N771_HELPER = ROOT / 'experiments/epoch_resync_profile/run.py'
N775_HELPER = ROOT / 'experiments/resync_burst_algebra/run.py'

s1 = importlib.util.spec_from_file_location('n771_mod', N771_HELPER)
M1 = importlib.util.module_from_spec(s1)
s1.loader.exec_module(M1)

s5 = importlib.util.spec_from_file_location('n775_mod', N775_HELPER)
M5 = importlib.util.module_from_spec(s5)
s5.loader.exec_module(M5)

TOP_46_BIGRAMS = [
    'th', 'he', 'in', 'er', 'an', 're', 'on', 'at', 'en', 'nd',
    'ti', 'es', 'or', 'te', 'of', 'ed', 'is', 'it', 'al', 'ar',
    'st', 'to', 'nt', 'ng', 'se', 'ha', 'as', 'ou', 'io', 'le',
    'e ', 't ', 'd ', 's ', 'n ', 'r ', 'y ', ' t', ' a', ' i',
    ' o', ' w', ' s', 'th', 'ea', 've',
]
# Ensure 46 unique bigrams not colliding; replace duplicate 'th' with 'hi'
TOP_46_BIGRAMS[43] = 'hi'
assert len(set(TOP_46_BIGRAMS)) == 46


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_83_token_panels(rng):
    """Build 9 panels of lengths LENGTHS using 83-token (37 singletons + 46 bigrams) alignment-matched texts."""
    chars = list('abcdefghijklmnopqrstuvwxyz0123456789 ')
    vocab = chars + TOP_46_BIGRAMS
    tok_id = {v: i for i, v in enumerate(vocab)}

    def gen_tokens(n):
        # Generate raw text longer than 2*n and greedily tokenize to exact length n
        raw = []
        while len(''.join(raw)) < 2 * n + 20:
            raw.append(rng.choice(M1.WORDS))
            raw.append(' ')
        s = ''.join(raw)
        toks = []
        i = 0
        while len(toks) < n and i < len(s):
            if i + 2 <= len(s) and s[i:i + 2] in tok_id:
                toks.append(tok_id[s[i:i + 2]])
                i += 2
            else:
                toks.append(tok_id[s[i]])
                i += 1
        return toks[:n]

    p = {name: gen_tokens(length) for name, length in M1.LENGTHS.items()}
    pre2 = gen_tokens(2)
    for name in M1.NAMES:
        p[name][1:3] = pre2
    open24 = gen_tokens(24)
    open24[:2] = pre2
    for name in ('E1', 'W1', 'E2'):
        p[name][1:25] = list(open24)
    p['W1'][29:33] = list(p['E1'][29:33])
    p['W1'][37:50] = list(p['E1'][37:50])

    open20 = gen_tokens(20)
    open20[:2] = pre2
    for name in ('E4', 'W4', 'E5'):
        p[name][1:21] = list(open20)
    p['E5'][25:28] = list(p['E4'][25:28])
    p['E5'][29:32] = list(p['E4'][29:32])
    p['E5'][38:41] = list(p['E4'][38:41])
    p['W4'][71:105] = list(p['E4'][68:102])
    p['E2'][34:62] = list(p['W1'][29:57])
    return p


def encrypt_F1(tok_dict, rng, trigger_period=38):
    """83-token pre-flattened + rare-trigger epoch S_k + k=1 anti-double fallback."""
    init_perm = list(range(83))
    rng.shuffle(init_perm)
    perm_step = list(range(83))
    rng.shuffle(perm_step)
    alt_perm = list(range(83))
    rng.shuffle(alt_perm)

    ct = {}
    for name, seq in tok_dict.items():
        cur = list(init_perm)
        out = [rng.randrange(83)]
        cnt = 0
        for t in range(1, len(seq)):
            tok = seq[t]
            sym = cur[tok]
            if sym == out[-1]:
                sym = cur[alt_perm[tok]]
                if sym == out[-1]:
                    sym = (sym + 1) % 83
            out.append(sym)
            cnt += 1
            # Trigger on rare token 35 ('9') or counter >= trigger_period
            if tok == 35 or cnt >= trigger_period:
                cnt = 0
                cur = [perm_step[x] for x in cur]
        ct[name] = out
    return ct


def encrypt_F2(pt_dict, rng, period):
    """Independent-phase periodic S_{t mod d} with 37-char 2-3 homophones and k=1 anti-double."""
    chars = list('abcdefghijklmnopqrstuvwxyz0123456789 ')
    phase_pools = []
    for _ in range(period):
        syms = list(range(83))
        rng.shuffle(syms)
        order = list(chars)
        rng.shuffle(order)
        pools = {}
        idx = 0
        for i, ch in enumerate(order):
            sz = 3 if i < 9 else 2
            pools[ch] = syms[idx:idx + sz]
            idx += sz
        phase_pools.append(pools)

    ct = {}
    for name, seq in pt_dict.items():
        out = [rng.randrange(83)]
        for t in range(1, len(seq)):
            pools = phase_pools[t % period]
            cands = pools[seq[t]]
            pick = cands[0] if cands[0] != out[-1] else cands[1]
            out.append(pick)
        ct[name] = out
    return ct


def encrypt_F3(pt_dict, rng, trigger_period=38):
    """37-char rare-epoch S_k + deterministic k=1 anti-double (no infinite-LRU drift)."""
    _, pools = M1.build_homophone_pools(rng)
    perm_step = list(range(83))
    rng.shuffle(perm_step)

    ct = {}
    for name, seq in pt_dict.items():
        cur_perm = list(range(83))
        out = [rng.randrange(83)]
        cnt = 0
        for t in range(1, len(seq)):
            ch = seq[t]
            cands = pools[ch]
            sym = cur_perm[cands[0]]
            if sym == out[-1]:
                sym = cur_perm[cands[1]]
            out.append(sym)
            cnt += 1
            if ch == '5' or cnt >= trigger_period:
                cnt = 0
                cur_perm = [perm_step[x] for x in cur_perm]
        ct[name] = out
    return ct


def evaluate_model(name, gen_fn, pt_fn, seeds):
    rows = []
    for seed in seeds:
        rng = random.Random(seed)
        pt = pt_fn(rng)
        ct = gen_fn(pt, rng)
        lc = M1.lag_counts(ct, max_lag=4)
        ic = M1.sliding_ic(ct, win=34)
        rm = M1.max_deranged_R(ct)
        rr, rc = M1.resync_cells(ct, min_run=3)
        loc = M5.measure_localized_resyncs(ct)
        rows.append({
            'seed': seed,
            'lag1': lc[1], 'lag2': lc[2], 'lag3': lc[3], 'lag4': lc[4],
            'mean_ic_34': ic['mean'],
            'max_R': rm['R'], 'max_L': rm['length'], 'max_w': rm['witness'],
            'resync_runs': rr, 'resync_cells': rc,
            'e1_w1_37_50_exact': loc['e1_w1_37_50_exact'],
            'e4_e5_25_28_exact': loc['e4_e5_25_28_exact'],
        })
    return {
        'samples': rows,
        'median_lag1': sorted(r['lag1'] for r in rows)[len(rows) // 2],
        'median_lag2': sorted(r['lag2'] for r in rows)[len(rows) // 2],
        'median_lag3': sorted(r['lag3'] for r in rows)[len(rows) // 2],
        'median_lag4': sorted(r['lag4'] for r in rows)[len(rows) // 2],
        'mean_ic_34': round(sum(r['mean_ic_34'] for r in rows) / len(rows), 6),
        'max_R_range': [min(r['max_R'] for r in rows), max(r['max_R'] for r in rows)],
        'count_R_ge_7': sum(1 for r in rows if r['max_R'] >= 7),
        'resync_cells_range': [min(r['resync_cells'] for r in rows), max(r['resync_cells'] for r in rows)],
        'e1_w1_37_50_exact_count': sum(1 for r in rows if r['e1_w1_37_50_exact']),
        'e4_e5_25_28_exact_count': sum(1 for r in rows if r['e4_e5_25_28_exact']),
    }


def main():
    t0 = time.monotonic()
    seeds = list(range(777000, 777016))
    models = {
        'F1_bigram83_rare_epoch': evaluate_model('F1', encrypt_F1, make_83_token_panels, seeds),
        'F2_periodic_d22_k1': evaluate_model('F2_22', lambda pt, rng: encrypt_F2(pt, rng, 22), M1.make_synthetic_plaintext, seeds),
        'F2_periodic_d29_k1': evaluate_model('F2_29', lambda pt, rng: encrypt_F2(pt, rng, 29), M1.make_synthetic_plaintext, seeds),
        'F3_char37_rare_epoch_k1': evaluate_model('F3', encrypt_F3, M1.make_synthetic_plaintext, seeds),
    }

    result = {
        'schema': 'n777-preflattened-epoch-periodic-v1',
        'models': models,
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'n771_helper': sha(N771_HELPER),
            'n775_helper': sha(N775_HELPER),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    summary = {
        k: {f: v2 for f, v2 in v.items() if f != 'samples'}
        for k, v in models.items()
    }
    summary['seconds'] = result['seconds']
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
