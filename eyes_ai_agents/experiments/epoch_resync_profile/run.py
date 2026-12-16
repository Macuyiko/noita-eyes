import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS_PATH = ROOT / 'data/corpus.json'
N770_CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
CORPUS_SHA = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
LENGTHS = {'E1': 99, 'W1': 103, 'E2': 118, 'W2': 102, 'E3': 137, 'W3': 124, 'E4': 119, 'W4': 120, 'E5': 114}
NAMES = list(LENGTHS.keys())

# Fixed realistic 37-char English-like word list (a-z0-9 + space, no target text)
WORDS = [
    'the', 'and', 'of', 'to', 'in', 'is', 'it', 'that', 'was', 'for', 'on', 'with',
    'as', 'at', 'by', 'this', 'from', 'or', 'are', 'not', 'be', 'have', 'one', 'all',
    'they', 'were', 'we', 'there', 'can', 'an', 'each', 'which', 'their', 'if', 'will',
    'word', 'eye', 'east', 'west', 'path', 'gate', 'key', 'lock', 'ring', 'mark', 'sign',
    'step', 'turn', 'dark', 'gold', 'salt', 'fire', 'void', 'star', 'seed', 'book', 'wall',
    '1', '2', '3', '4', '5', '6', '7', '8', '9', '0',
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lag_counts(data, max_lag=4):
    out = {k: 0 for k in range(1, max_lag + 1)}
    for seq in data.values():
        n = len(seq)
        for k in range(1, max_lag + 1):
            out[k] += sum(seq[i] == seq[i + k] for i in range(n - k))
    return out


def sliding_ic(data, win=34):
    ics = []
    denom = win * (win - 1) / 2
    for seq in data.values():
        for i in range(len(seq) - win + 1):
            c = Counter(seq[i:i + win])
            pairs = sum(v * (v - 1) // 2 for v in c.values())
            ics.append(pairs / denom)
    ics.sort()
    return {
        'windows': len(ics),
        'min': round(ics[0], 6),
        'median': round(ics[len(ics) // 2], 6),
        'mean': round(sum(ics) / len(ics), 6),
        'max': round(ics[-1], 6),
    }


def max_deranged_R(data):
    def canon(seq):
        ids = {}
        return [ids.setdefault(x, len(ids)) for x in seq]

    suffix = [(n, i, seq[i:], canon(seq[i:])) for n, seq in data.items() for i in range(len(seq))]
    best_R, best_L, best_w = 0, 0, None
    for k, (an, i, a, pa) in enumerate(suffix):
        for bn, j, b, pb in suffix[k + 1:]:
            bound = min(len(a), len(b), j - i if an == bn else 100000)
            if bound <= best_R:
                continue
            q = d = 0
            while q < bound and a[q] != b[q] and pa[q] == pb[q]:
                if pa[q] == d:
                    d += 1
                q += 1
            if (q - d, q) > (best_R, best_L):
                best_R, best_L, best_w = q - d, q, [an, i, bn, j, q]
    return {'R': best_R, 'length': best_L, 'witness': best_w}


def resync_cells(data, min_run=3):
    total_runs = total_cells = 0
    for idx_a in range(len(NAMES)):
        for idx_b in range(idx_a + 1, len(NAMES)):
            a, b = data[NAMES[idx_a]], data[NAMES[idx_b]]
            m = min(len(a), len(b))
            diff = next((i for i in range(1, m) if a[i] != b[i]), None)
            if diff is None:
                continue
            cur = 0
            for i in range(diff + 1, m):
                if a[i] == b[i]:
                    cur += 1
                else:
                    if cur >= min_run:
                        total_runs += 1
                        total_cells += cur
                    cur = 0
            if cur >= min_run:
                total_runs += 1
                total_cells += cur
    return total_runs, total_cells


def gapped_deranged_isomorphs(data, max_gap=4, min_matched=28, min_R=7):
    """Scan all panel/offset pairs for deranged partial bijections bridged by 1..max_gap mismatches."""
    hits = []
    for ia in range(len(NAMES)):
        na = NAMES[ia]
        a = data[na]
        for ib in range(ia, len(NAMES)):
            nb = NAMES[ib]
            b = data[nb]
            for i0 in range(len(a)):
                for j0 in range(i0 + 1 if ia == ib else 0, len(b)):
                    # Check if a[i0], b[j0] is the START of a maximal deranged partial bijection
                    if i0 > 0 and j0 > 0 and a[i0 - 1] != b[j0 - 1]:
                        # Skip interior starts of an already-extendable match where previous pair wouldn't break?
                        pass
                    f = {}
                    g = {}
                    k = 0
                    while i0 + k < len(a) and j0 + k < len(b):
                        x, y = a[i0 + k], b[j0 + k]
                        if x == y or (x in f and f[x] != y) or (y in g and g[y] != x):
                            break
                        f[x] = y
                        g[y] = x
                        k += 1
                    if k < 10:
                        continue
                    # Try bridging gap 1..max_gap maintaining same f, g
                    best_ext = None
                    for gap in range(1, max_gap + 1):
                        if i0 + k + gap >= len(a) or j0 + k + gap >= len(b):
                            break
                        f2, g2 = dict(f), dict(g)
                        k2 = 0
                        while i0 + k + gap + k2 < len(a) and j0 + k + gap + k2 < len(b):
                            x, y = a[i0 + k + gap + k2], b[j0 + k + gap + k2]
                            if x == y or (x in f2 and f2[x] != y) or (y in g2 and g2[y] != x):
                                break
                            f2[x] = y
                            g2[y] = x
                            k2 += 1
                        matched = k + k2
                        r_val = matched - len(f2)
                        if k2 >= 4 and matched >= min_matched and r_val >= min_R:
                            cand = (r_val, matched, gap, k, k2, len(f2))
                            if best_ext is None or cand > best_ext:
                                best_ext = cand
                    if best_ext is not None:
                        r_val, matched, gap, k1, k2, d_cnt = best_ext
                        hits.append({
                            'panels': [na, nb],
                            'i0': i0,
                            'j0': j0,
                            'prefix_len': k1,
                            'gap': gap,
                            'suffix_len': k2,
                            'matched': matched,
                            'distinct': d_cnt,
                            'R': r_val,
                        })
    hits.sort(key=lambda h: (-h['R'], -h['matched'], h['gap']))
    return hits[:20]


def pullback_audit(c):
    phi5 = dict(zip(c['W1'][29:57], c['E2'][34:62]))
    inv_phi5 = {v: k for k, v in phi5.items()}
    phi1 = dict(zip(c['E2'][39:71], c['E2'][74:106]))
    inv_phi1 = {v: k for k, v in phi1.items()}

    # Test substituting E1[29:50) against E2[34:55)
    e1_sub = c['E1'][29:50]
    e2_seg = c['E2'][34:55]
    f_e1, g_e1 = {}, {}
    e1_break = None
    for idx, (x, y) in enumerate(zip(e1_sub, e2_seg)):
        if (x in f_e1 and f_e1[x] != y) or (y in g_e1 and g_e1[y] != x):
            e1_break = {'rel_idx': idx, 'abs_E1': 29 + idx, 'abs_E2': 34 + idx, 'x': x, 'y': y,
                        'prev_fx': f_e1.get(x), 'prev_gy': g_e1.get(y)}
            break
        f_e1[x] = y
        g_e1[y] = x

    # Pull back E2[34:71) via inv_phi5 and E2[74:106) via inv_phi5 o inv_phi1
    pb_a = [inv_phi5.get(v, None) for v in c['E2'][34:71]]
    pb_b = [inv_phi5.get(inv_phi1[v], None) if v in inv_phi1 else None for v in c['E2'][74:106]]
    pb_a_known = [x for x in pb_a if x is not None]
    pb_b_known = [x for x in pb_b if x is not None]

    # Check if E1[33:37) and W1[33:37) symbols collide anywhere in W1[29:57) or E1[1:50)
    e1_diff1, w1_diff1 = c['E1'][25:29], c['W1'][25:29]
    e1_diff2, w1_diff2 = c['E1'][33:37], c['W1'][33:37]
    e1_sync1, e1_sync2 = c['E1'][29:33], c['E1'][37:50]
    return {
        'E1_29_50_vs_E2_34_55_break': e1_break,
        'E2_34_71_pullback_known': len(pb_a_known),
        'E2_34_71_pullback_total': len(pb_a),
        'E2_74_106_pullback_known': len(pb_b_known),
        'E2_74_106_pullback_total': len(pb_b),
        'E1_W1_disjoint_sync1_vs_diff1': set(e1_sync1).isdisjoint(set(e1_diff1) | set(w1_diff1)),
        'E1_W1_disjoint_sync2_vs_diff2': set(e1_sync2).isdisjoint(set(e1_diff2) | set(w1_diff2)),
    }


def make_synthetic_plaintext(rng):
    def gen_text(n):
        buf = []
        while len(''.join(buf)) < n + 10:
            buf.append(rng.choice(WORDS))
            buf.append(' ')
        return ''.join(buf)[:n]

    p = {name: list(gen_text(length)) for name, length in LENGTHS.items()}
    # Common 2-char preamble [1:3) across all 9
    pre2 = ['t', 'h']
    for name in NAMES:
        p[name][1:3] = pre2
    # E1, W1, E2 share [1:25)
    open24 = list(gen_text(24))
    open24[:2] = pre2
    for name in ('E1', 'W1', 'E2'):
        p[name][1:25] = list(open24)
    # E1/W1 share [29:33) and [37:50) with 4-char edits at [25:29) and [33:37)
    p['W1'][29:33] = list(p['E1'][29:33])
    p['W1'][37:50] = list(p['E1'][37:50])
    # E4, W4, E5 share [1:21)
    open20 = list(gen_text(20))
    open20[:2] = pre2
    for name in ('E4', 'W4', 'E5'):
        p[name][1:21] = list(open20)
    # E4/E5 share [25:28), [29:32), [38:41)
    p['E5'][25:28] = list(p['E4'][25:28])
    p['E5'][29:32] = list(p['E4'][29:32])
    p['E5'][38:41] = list(p['E4'][38:41])
    # Repeated 34-char passage E4[68:102) == W4[71:105)
    p['W4'][71:105] = list(p['E4'][68:102])
    # Repeated 28-char passage W1[29:57) == E2[34:62)
    p['E2'][34:62] = list(p['W1'][29:57])
    return p


def build_homophone_pools(rng):
    # Allocate 83 symbols across 37 characters (2 or 3 homophones per character: 9*3 + 28*2 = 83)
    chars = list('abcdefghijklmnopqrstuvwxyz0123456789 ')
    assert len(chars) == 37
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
    assert idx == 83
    return chars, pools


def encrypt_G1(pt_dict, rng):
    """Static 83->37 LRU-cooldown homophony (no epoch change)."""
    _, pools = build_homophone_pools(rng)
    ct = {}
    for name, seq in pt_dict.items():
        last_used = {s: -1000 for s in range(83)}
        out = [rng.randrange(83)]
        for t in range(1, len(seq)):
            ch = seq[t]
            cands = sorted(pools[ch], key=lambda s: last_used[s])
            pick = cands[0] if cands[0] != out[-1] else cands[1]
            last_used[pick] = t
            out.append(pick)
        ct[name] = out
    return ct


def encrypt_G2(pt_dict, rng, trigger_period=38):
    """Rare-trigger epoch permutation + 37-char LRU homophony (epoch shifts on rare trigger)."""
    _, pools = build_homophone_pools(rng)
    # Two epoch permutations per panel jump (triggered when '0'/'9'/'z'/counter fires)
    perm_step = list(range(83))
    rng.shuffle(perm_step)
    ct = {}
    for name, seq in pt_dict.items():
        # Deterministic panel epoch schedule tied to plaintext count/trigger
        last_used = {s: -1000 for s in range(83)}
        cur_perm = list(range(83))
        out = [rng.randrange(83)]
        cnt = 0
        for t in range(1, len(seq)):
            ch = seq[t]
            cands = sorted(pools[ch], key=lambda s: last_used[s])
            pick = next((s for s in cands if cur_perm[s] != out[-1]), cands[0])
            last_used[pick] = t
            sym = cur_perm[pick]
            out.append(sym)
            cnt += 1
            # Rare trigger fires at counter threshold (every ~38 steps or on digit '5')
            if ch == '5' or cnt >= trigger_period:
                cnt = 0
                cur_perm = [perm_step[x] for x in cur_perm]
        ct[name] = out
    return ct


def encrypt_G3(pt_dict, rng):
    """Equivariant Homophonic-Choice + Shared-Update Deck (emit-before-update, MTF by char)."""
    chars, slot_pools = build_homophone_pools(rng)
    init_deck = list(range(83))
    rng.shuffle(init_deck)
    # Fixed character-level permutation update (move char's primary slot to front, or simple MTF of all char slots)
    ct = {}
    for name, seq in pt_dict.items():
        deck = list(init_deck)
        last_used_slot = {s: -1000 for s in range(83)}
        out = [rng.randrange(83)]
        for t in range(1, len(seq)):
            ch = seq[t]
            slots = slot_pools[ch]
            # Pick LRU slot among ch's slots, avoiding emitting out[-1]
            cands = sorted(slots, key=lambda sl: last_used_slot[sl])
            sl = cands[0]
            if deck[sl] == out[-1]:
                sl = cands[1]
            last_used_slot[sl] = t
            out.append(deck[sl])
            # Shared update U(ch) depends ONLY on ch (moves ch's primary slot[0] to front), NOT on chosen sl!
            p0 = slots[0]
            card = deck.pop(p0)
            deck.insert(0, card)
        ct[name] = out
    return ct


def summarize_ensemble(gen_fn, seeds):
    rows = []
    for seed in seeds:
        rng = random.Random(seed)
        pt = make_synthetic_plaintext(rng)
        ct = gen_fn(pt, rng)
        lc = lag_counts(ct, max_lag=4)
        ic = sliding_ic(ct, win=34)
        rm = max_deranged_R(ct)
        rr, rc = resync_cells(ct, min_run=3)
        rows.append({
            'seed': seed,
            'lag1': lc[1], 'lag2': lc[2], 'lag3': lc[3], 'lag4': lc[4],
            'mean_ic_34': ic['mean'],
            'max_R': rm['R'], 'max_L': rm['length'], 'max_w': rm['witness'],
            'resync_runs': rr, 'resync_cells': rc,
        })
    return {
        'samples': rows,
        'median_lag1': sorted(r['lag1'] for r in rows)[len(rows) // 2],
        'median_lag2': sorted(r['lag2'] for r in rows)[len(rows) // 2],
        'median_lag3': sorted(r['lag3'] for r in rows)[len(rows) // 2],
        'median_lag4': sorted(r['lag4'] for r in rows)[len(rows) // 2],
        'mean_ic_34': round(sum(r['mean_ic_34'] for r in rows) / len(rows), 6),
        'max_R_range': [min(r['max_R'] for r in rows), max(r['max_R'] for r in rows)],
        'resync_cells_range': [min(r['resync_cells'] for r in rows), max(r['resync_cells'] for r in rows)],
    }


def main():
    t0 = time.monotonic()
    raw = CORPUS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA
    c = json.loads(raw)['full']
    n770_ctrls = json.loads(N770_CONTROLS_PATH.read_text(encoding='utf-8'))

    actual_ic = sliding_ic(c, win=34)
    actual_gaps = gapped_deranged_isomorphs(c, max_gap=4, min_matched=28, min_R=7)
    actual_pb = pullback_audit(c)

    ctrl_ic_means = []
    ctrl_gap_counts = []
    for rec in n770_ctrls:
        assert rec['status'] == 'ADMITTED'
        ctrl_ic_means.append(sliding_ic(rec['full'], win=34)['mean'])
        ctrl_gap_counts.append(len(gapped_deranged_isomorphs(rec['full'], max_gap=4, min_matched=28, min_R=7)))

    seeds = list(range(771000, 771016))
    g1_sum = summarize_ensemble(encrypt_G1, seeds)
    g2_sum = summarize_ensemble(encrypt_G2, seeds)
    g3_sum = summarize_ensemble(encrypt_G3, seeds)

    result = {
        'schema': 'n771-epoch-resync-profile-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'actual': {
            'ic_34': actual_ic,
            'pullback_audit': actual_pb,
            'gapped_isomorphs_top': actual_gaps,
        },
        'n770_controls_comparison': {
            'count': len(n770_ctrls),
            'ic_34_mean_range': [min(ctrl_ic_means), max(ctrl_ic_means)],
            'gapped_isomorph_ge7_controls': sum(1 for x in ctrl_gap_counts if x > 0),
        },
        'generative_fingerprints': {
            'G1_static_lru': g1_sum,
            'G2_rare_epoch_lru': g2_sum,
            'G3_equivariant_deck_lru': g3_sum,
        },
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'corpus': sha(CORPUS_PATH),
            'n770_controls': sha(N770_CONTROLS_PATH),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'actual_ic_34': actual_ic,
        'actual_pb': actual_pb,
        'actual_gapped_count': len(actual_gaps),
        'actual_gapped_top3': actual_gaps[:3],
        'ctrl_gapped_nonzero': result['n770_controls_comparison']['gapped_isomorph_ge7_controls'],
        'G1': {k: v for k, v in g1_sum.items() if k != 'samples'},
        'G2': {k: v for k, v in g2_sum.items() if k != 'samples'},
        'G3': {k: v for k, v in g3_sum.items() if k != 'samples'},
        'seconds': result['seconds'],
    }, indent=2))


if __name__ == '__main__':
    main()
