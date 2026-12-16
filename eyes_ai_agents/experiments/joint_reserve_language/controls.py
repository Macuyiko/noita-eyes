"""N44 exact raw/context controls and whole-candidate-pool dictionary controls."""
import copy
import json
import random
from collections import Counter, defaultdict

from inputs import ROOT, NAMES, digest, seed, sha, prefix, encode


def fixed_mask(corpus):
    path = ROOT / 'results/conditional_gap.json'
    assert sha(path) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    report = json.loads(path.read_text())
    assert report['hashes']['data/corpus.json'] == sha(ROOT / 'data/corpus.json')
    mask = {name: set(report['mask_fixed_indices'][name]) for name in NAMES}
    assert sum(map(len, mask.values())) == 534
    return mask


def raw_control(corpus, pinned, j):
    rng = random.Random(seed('raw-control', j))
    raw, permutations = {}, {}
    for name in NAMES:
        row, groups = corpus[name], defaultdict(list)
        cut = 2 * len(row) // 3
        train, suffix = Counter(row[:cut]), Counter(row[cut:])
        frozen = {row[t] for t in pinned[name]}
        for c in range(83):
            if c not in frozen:
                groups[train[c], suffix[c]].append(c)
        permutation = list(range(83))
        for _, members in sorted(groups.items()):
            for c, image in zip(members, rng.sample(members, len(members))):
                permutation[c] = image
        raw[name] = [permutation[c] for c in row]
        permutations[name] = permutation
    return raw, permutations


def global_equivalent(left, right):
    forward, backward = {}, {}
    for name in left:
        for a, b in zip(left[name], right[name]):
            if (a in forward and forward[a] != b) or (b in backward and backward[b] != a):
                return False
            forward[a], backward[b] = b, a
    return True


def raw_invariants(original, raw, pinned):
    changed = 0
    for name in NAMES:
        a, b = original[name], raw[name]
        assert len(a) == len(b)
        cut = 2 * len(a) // 3
        assert Counter(a[:cut]) == Counter(b[:cut]) and Counter(a[cut:]) == Counter(b[cut:])
        assert all(a[t] == b[t] for t in pinned[name])
        assert all(x != y for x, y in zip(b, b[1:]))
        pairs = set(zip(a, b))
        assert len(pairs) == len(set(a)) == len(set(b))
        changed += sum(x != y for x, y in zip(a, b))
    return {'changed_cells': changed, 'global_renaming_equivalent': global_equivalent(original, raw)}


def conditional_view(v, j):
    rng = random.Random(seed('conditional-control', j, v['top']))
    out, permutations = copy.deepcopy(v), {}
    K = set(v['seen_ids'])
    order = [name for name in NAMES if name in v['symbol_rows']] + sorted(set(v['symbol_rows']) - set(NAMES))
    for name in order:
        row = v['symbol_rows'][name]
        present = set(row[:2 * len(row) // 3])
        groups = defaultdict(list)
        for c in range(26):
            groups[c in K, c in present].append(c)
        permutation = list(range(26))
        for _, members in sorted(groups.items()):
            for c, image in zip(members, rng.sample(members, len(members))):
                permutation[c] = image
        out['symbol_rows'][name] = [permutation[c] if c >= 0 else -1 for c in row]
        out['lookup_by_panel'][name] = [v['lookup_by_panel'][name][permutation.index(c)] for c in range(26)]
        permutations[name] = permutation
    out['symbol_sha256'] = digest(out['symbol_rows'])
    # The physical key and every full known/unknown cell are unchanged.
    assert prefix_presence(v) == prefix_presence(out)
    assert {name: [c in K for c in row] for name, row in out['symbol_rows'].items()} == v['supported']
    for name, row in out['symbol_rows'].items():
        ranks = [out['lookup_by_panel'][name][c] if c >= 0 else v['rank_rows'][name][t] for t, c in enumerate(row)]
        assert ranks == v['rank_rows'][name]
        assert encode(ranks, v['initial_deck']) == encode(v['rank_rows'][name], v['initial_deck'])
    changed = sum(a != b and a in K for name, row in v['symbol_rows'].items()
                  for a, b in zip(row[:2 * len(row) // 3], out['symbol_rows'][name][:2 * len(row) // 3]))
    info = {'top': v['top'], 'permutations_sha256': digest(permutations), 'symbol_sha256': out['symbol_sha256'],
            'changed_supported_prefix_cells': changed,
            'global_renaming_equivalent': global_equivalent(v['symbol_rows'], out['symbol_rows'])}
    return out, info


def prefix_presence(v):
    return {name: sorted(set(row[:2 * len(row) // 3])) for name, row in v['symbol_rows'].items()}


def conditional_pool(pool, j):
    transformed, records = [], []
    for v in pool:
        new, info = conditional_view(v, j)
        transformed.append(new)
        records.append(info)
    passed = bool(pool) and all(r['changed_supported_prefix_cells'] > 0 and not r['global_renaming_equivalent'] for r in records)
    return transformed, {'index': j, 'candidates': records, 'nondegenerate': passed}
