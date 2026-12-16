import hashlib
import importlib.util
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N771_HELPER = ROOT / 'experiments/epoch_resync_profile/run.py'
N772_HELPER = ROOT / 'experiments/periodic_and_group_clock_audit/run.py'
CORPUS_PATH = ROOT / 'data/corpus.json'
CORPUS_SHA = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'

s1 = importlib.util.spec_from_file_location('n771_mod', N771_HELPER)
M1 = importlib.util.module_from_spec(s1)
s1.loader.exec_module(M1)

s2 = importlib.util.spec_from_file_location('n772_mod', N772_HELPER)
M2 = importlib.util.module_from_spec(s2)
s2.loader.exec_module(M2)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encrypt_G3b(pt_dict, rng, cooldown_k):
    """Equivariant emit-before-update MTF deck with bounded k-step output cooldown."""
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
            card = deck.pop(p0)
            deck.insert(0, card)
        ct[name] = out
    return ct


def compute_periodic_stats(corpus, windows, d):
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    nodes_by_phase = {r: set() for r in range(d)}
    for seq in corpus.values():
        for t, sym in enumerate(seq):
            nodes_by_phase[t % d].add(sym)

    for w in windows:
        sa, sb = w['start_a'], w['start_b']
        for idx, (x, y) in enumerate(zip(w['left'], w['right'], strict=True)):
            union((sa + idx) % d, (sb + idx) % d) if False else None
            ra, rb = (sa + idx) % d, (sb + idx) % d
            nodes_by_phase[ra].add(x)
            nodes_by_phase[rb].add(y)
            union((ra, x), (rb, y))

    # Check injectivity per phase and count non-trivial merged classes
    for r, syms in nodes_by_phase.items():
        seen_r = set()
        for s in syms:
            rt = find((r, s))
            if rt in seen_r:
                return None
            seen_r.add(rt)

    # Lower bound on plaintext alphabet size = max over phases of distinct observed symbols in that phase
    # (and total distinct roots among window-touched nodes vs all observed nodes)
    max_phase_syms = max(len(syms) for syms in nodes_by_phase.values())
    min_phase_syms = min(len(syms) for syms in nodes_by_phase.values())
    all_roots = {find((r, s)) for r, syms in nodes_by_phase.items() for s in syms}
    total_nodes = sum(len(syms) for syms in nodes_by_phase.values())
    return {
        'd': d,
        'total_phase_sym_pairs': total_nodes,
        'merged_roots_total': len(all_roots),
        'merges_achieved': total_nodes - len(all_roots),
        'min_syms_in_a_phase': min_phase_syms,
        'max_syms_in_a_phase': max_phase_syms,
    }


def main():
    t0 = time.monotonic()
    raw = CORPUS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA
    c = json.loads(raw)['full']

    seeds = list(range(773000, 773016))
    g3b_results = {}
    for k in (1, 2, 3):
        rows = []
        for seed in seeds:
            rng = random.Random(seed)
            pt = M1.make_synthetic_plaintext(rng)
            ct = encrypt_G3b(pt, rng, cooldown_k=k)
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
        g3b_results[f'cooldown_k{k}'] = {
            'samples': rows,
            'median_lag1': sorted(r['lag1'] for r in rows)[len(rows) // 2],
            'median_lag2': sorted(r['lag2'] for r in rows)[len(rows) // 2],
            'median_lag3': sorted(r['lag3'] for r in rows)[len(rows) // 2],
            'median_lag4': sorted(r['lag4'] for r in rows)[len(rows) // 2],
            'mean_ic_34': round(sum(r['mean_ic_34'] for r in rows) / len(rows), 6),
            'max_R_range': [min(r['max_R'] for r in rows), max(r['max_R'] for r in rows)],
            'resync_cells_range': [min(r['resync_cells'] for r in rows), max(r['resync_cells'] for r in rows)],
        }

    # Check periodic structural stats for d <= 40 surviving H1+H3+H5
    win_defs = {
        'H1': {'name': 'H1', 'start_a': 39, 'start_b': 74, 'left': c['E2'][39:71], 'right': c['E2'][74:106]},
        'H3': {'name': 'H3', 'start_a': 68, 'start_b': 71, 'left': c['E4'][68:102], 'right': c['W4'][71:105]},
        'H5': {'name': 'H5', 'start_a': 29, 'start_b': 34, 'left': c['W1'][29:57], 'right': c['E2'][34:62]},
    }
    ws = [win_defs['H1'], win_defs['H3'], win_defs['H5']]
    periodic_stats = []
    for d in range(1, 41):
        st = compute_periodic_stats(c, ws, d)
        if st is not None:
            periodic_stats.append(st)

    result = {
        'schema': 'n773-cooldown-deck-and-periodic-stats-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'g3b_equivariant_deck': g3b_results,
        'periodic_surviving_stats_d_le_40': periodic_stats,
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'corpus': sha(CORPUS_PATH),
            'n771_helper': sha(N771_HELPER),
            'n772_helper': sha(N772_HELPER),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'g3b_summary': {
            k: {f: v2 for f, v2 in v.items() if f != 'samples'}
            for k, v in g3b_results.items()
        },
        'periodic_d_le_40': periodic_stats[:8],
        'seconds': result['seconds'],
    }, indent=2))


if __name__ == '__main__':
    main()
