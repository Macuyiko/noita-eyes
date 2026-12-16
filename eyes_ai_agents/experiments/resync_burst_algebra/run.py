import hashlib
import importlib.util
import json
import random
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS_PATH = ROOT / 'data/corpus.json'
N771_HELPER = ROOT / 'experiments/epoch_resync_profile/run.py'
N774_HELPER = ROOT / 'experiments/nonfront_cooldown_decks/run.py'
CORPUS_SHA = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'

s1 = importlib.util.spec_from_file_location('n771_mod', N771_HELPER)
M1 = importlib.util.module_from_spec(s1)
s1.loader.exec_module(M1)

s4 = importlib.util.spec_from_file_location('n774_mod', N774_HELPER)
M4 = importlib.util.module_from_spec(s4)
s4.loader.exec_module(M4)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_homophone_burst_pt(rng):
    """Same plaintext on E1/W1[1:50) and E4/E5[1:41), with differing slot selection tested via per-panel cooldown perturbation."""
    pt = M1.make_synthetic_plaintext(rng)
    pt['W1'][25:50] = list(pt['E1'][25:50])
    pt['E5'][21:41] = list(pt['E4'][21:41])
    return pt


def encrypt_G3c_with_panel_perturb(pt_dict, rng, mode, cooldown_k, perturb_positions):
    """G3c where specified (panel, pos) use alternate slot[1] to model homophone-only divergence."""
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
            if (name, t) in perturb_positions and len(slots) > 1:
                cands = [slots[1]] + [s for s in slots if s != slots[1]]
            else:
                cands = slots
            sl = next((s for s in cands if deck[s] not in recent), None)
            if sl is None:
                sl = next((s for s in cands if deck[s] != out[-1]), cands[0])
            out.append(deck[sl])
            p0 = slots[0]
            if mode == 'MTB':
                card = deck.pop(p0)
                deck.append(card)
            elif mode == 'ROT1_SWAP':
                deck = deck[1:] + deck[:1]
                deck[0], deck[p0] = deck[p0], deck[0]
            else:
                raise ValueError(mode)
        ct[name] = out
    return ct


def measure_localized_resyncs(ct):
    e1_w1_29_33 = sum(x == y for x, y in zip(ct['E1'][29:33], ct['W1'][29:33]))
    e1_w1_37_50 = sum(x == y for x, y in zip(ct['E1'][37:50], ct['W1'][37:50]))
    e4_e5_25_28 = sum(x == y for x, y in zip(ct['E4'][25:28], ct['E5'][25:28]))
    e4_e5_29_32 = sum(x == y for x, y in zip(ct['E4'][29:32], ct['E5'][29:32]))
    e4_e5_38_41 = sum(x == y for x, y in zip(ct['E4'][38:41], ct['E5'][38:41]))
    return {
        'e1_w1_29_33_exact': e1_w1_29_33 == 4,
        'e1_w1_37_50_exact': e1_w1_37_50 == 13,
        'e4_e5_25_28_exact': e4_e5_25_28 == 3,
        'e4_e5_29_32_exact': e4_e5_29_32 == 3,
        'e4_e5_38_41_exact': e4_e5_38_41 == 3,
        'e1_w1_37_50_matches': e1_w1_37_50,
    }


def audit_actual_bursts(c):
    # 3-way structure in E4, W4, E5 across [20:50)
    tri_rows = []
    for t in range(20, 50):
        a, b, e = c['E4'][t], c['W4'][t], c['E5'][t]
        eq = []
        if a == b:
            eq.append('E4=W4')
        if a == e:
            eq.append('E4=E5')
        if b == e:
            eq.append('W4=E5')
        if eq:
            tri_rows.append({'pos': t, 'E4': a, 'W4': b, 'E5': e, 'eq': eq})

    # Homophone-burst equivalence closure (R-B)
    pairs = []
    for t in list(range(25, 29)) + list(range(33, 37)):
        pairs.append(('E1/W1', t, c['E1'][t], c['W1'][t]))
    for t in list(range(21, 25)) + [28] + list(range(32, 38)):
        if c['E4'][t] != c['E5'][t]:
            pairs.append(('E4/E5', t, c['E4'][t], c['E5'][t]))

    parent = {i: i for i in range(83)}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for _, _, x, y in pairs:
        union(x, y)

    classes = {}
    for s in range(83):
        classes.setdefault(find(s), []).append(s)
    nontrivial = sorted([sorted(v) for v in classes.values() if len(v) > 1], key=lambda v: (-len(v), v))

    # Count adjacent corpus pairs falling in the same merged class
    adj_same_class = []
    for name, seq in c.items():
        for t in range(len(seq) - 1):
            if find(seq[t]) == find(seq[t + 1]):
                adj_same_class.append({'panel': name, 'pos': t, 'a': seq[t], 'b': seq[t + 1], 'class': sorted(classes[find(seq[t])])})

    return {
        'E4_W4_E5_20_to_50_matches': tri_rows,
        'rb_pair_count': len(pairs),
        'rb_pairs': [{'tag': tag, 'pos': t, 'a': x, 'b': y} for tag, t, x, y in pairs],
        'rb_total_classes': len(classes),
        'rb_nontrivial_classes': nontrivial,
        'rb_max_class_size': max(len(v) for v in classes.values()),
        'rb_adjacent_same_class_count': len(adj_same_class),
        'rb_adjacent_same_class_examples': adj_same_class[:15],
    }


def main():
    t0 = time.monotonic()
    raw = CORPUS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA
    c = json.loads(raw)['full']

    actual_audit = audit_actual_bursts(c)

    seeds = list(range(775000, 775016))
    perturbs = (
        {('W1', t) for t in list(range(25, 29)) + list(range(33, 37))}
        | {('E5', t) for t in list(range(21, 25)) + [28] + list(range(32, 38))}
    )

    sim_summary = {}
    for mode in ('MTB', 'ROT1_SWAP'):
        # 1. Distinct-word bursts
        d_rows = []
        # 2. Homophone-only bursts
        h_rows = []
        for seed in seeds:
            rng1 = random.Random(seed)
            pt1 = M1.make_synthetic_plaintext(rng1)
            ct1 = M4.encrypt_G3c(pt1, rng1, mode=mode, cooldown_k=1)
            d_rows.append(measure_localized_resyncs(ct1))

            rng2 = random.Random(seed)
            pt2 = make_homophone_burst_pt(rng2)
            ct2 = encrypt_G3c_with_panel_perturb(pt2, rng2, mode=mode, cooldown_k=1, perturb_positions=perturbs)
            h_rows.append(measure_localized_resyncs(ct2))

        for tag, rows in ((f'{mode}_distinct_bursts', d_rows), (f'{mode}_homophone_bursts', h_rows)):
            sim_summary[tag] = {
                'e1_w1_29_33_exact_count': sum(r['e1_w1_29_33_exact'] for r in rows),
                'e1_w1_37_50_exact_count': sum(r['e1_w1_37_50_exact'] for r in rows),
                'e4_e5_25_28_exact_count': sum(r['e4_e5_25_28_exact'] for r in rows),
                'e4_e5_29_32_exact_count': sum(r['e4_e5_29_32_exact'] for r in rows),
                'e4_e5_38_41_exact_count': sum(r['e4_e5_38_41_exact'] for r in rows),
                'e1_w1_37_50_match_range': [min(r['e1_w1_37_50_matches'] for r in rows), max(r['e1_w1_37_50_matches'] for r in rows)],
            }

    result = {
        'schema': 'n775-resync-burst-algebra-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'actual_burst_audit': actual_audit,
        'localized_resync_simulations': sim_summary,
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'corpus': sha(CORPUS_PATH),
            'n771_helper': sha(N771_HELPER),
            'n774_helper': sha(N774_HELPER),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'actual_rb_classes': actual_audit['rb_nontrivial_classes'],
        'actual_rb_total_classes': actual_audit['rb_total_classes'],
        'actual_rb_adj_same_class': actual_audit['rb_adjacent_same_class_count'],
        'actual_tri_matches_count': len(actual_audit['E4_W4_E5_20_to_50_matches']),
        'sim_summary': sim_summary,
        'seconds': result['seconds'],
    }, indent=2))


if __name__ == '__main__':
    main()
