"""N1133: do panels change together at every divergence point?

Descriptive, retrospective (all data previously exposed). Windows/offsets come
from N1056 and the N1132 census; no cipher, alphabet or plaintext premise.
Zero-based, header-inclusive, half-open; positions on the first-named panel.
"""
import hashlib
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eyes import load_corpus  # noqa: E402

NAMES = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
corpus = load_corpus()
C = dict(corpus) if isinstance(corpus, dict) else dict(zip(NAMES, corpus))


def window_map(a, b, d, lo, hi):
    A, B = C[a], C[b]
    f, g = {}, {}
    for i in range(lo, hi):
        x, y = A[i], B[i + d]
        if f.get(x, y) != y or g.get(y, x) != x:
            return None
        f[x], g[y] = y, x
    return f


def split_summary(a, b, d1, lo, d2, hi, max_gap=8):
    rows = []
    for end1 in range(lo + 1, hi):
        for start2 in range(end1, min(hi, end1 + max_gap + 1)):
            f1, f2 = window_map(a, b, d1, lo, end1), window_map(a, b, d2, start2, hi)
            if f1 is not None and f2 is not None:
                shared = set(f1) & set(f2)
                rows.append((end1, start2, sum(f1[x] == f2[x] for x in shared), len(shared)))
    return {'pair': f'{a}/{b}', 'piece1': f'{a}[{lo}:end1)@{d1:+d}', 'piece2': f'{a}[start2:{hi})@{d2:+d}',
            'single_map': d1 == d2 and window_map(a, b, d1, lo, hi) is not None,
            'end1_range': [min(r[0] for r in rows), max(r[0] for r in rows)] if rows else None,
            'start2_range': [min(r[1] for r in rows), max(r[1] for r in rows)] if rows else None,
            'kept_partner_range': [min(r[2] for r in rows), max(r[2] for r in rows)] if rows else None,
            'shared_label_range': [min(r[3] for r in rows), max(r[3] for r in rows)] if rows else None}


def triangle(n, m, k):
    t = {x: m[n[x]] for x in n if n[x] in m}
    shared = set(t) & set(k)
    return {'agree': sum(t[x] == k[x] for x in shared), 'shared': len(shared)}


# 1. Literal opening tree: first body position (>=1) where two panels differ.
prefix = {f'{a}/{b}': next(i for i in range(1, 200) if C[a][i] != C[b][i])
          for a, b in itertools.combinations(NAMES, 2)}
nodes = {}
for p in sorted(set(prefix.values())):
    groups = {}
    for n in NAMES:
        groups.setdefault(tuple(C[n][1:p]), []).append(n)
    for members in groups.values():
        if len(members) > 1:
            branches = {}
            for n in members:
                branches.setdefault(C[n][p], []).append(n)
            if len(branches) > 1:
                nodes[f'{p}:{"".join(members)}'] = sorted(branches.values())

# 2. Cluster 1, second junction (W1/E2 +5 -> +10), all three pairs.
c1j2 = [split_summary('E1', 'W1', 0, 42, +2, 78),
        split_summary('E1', 'E2', +5, 29, +12, 78),
        split_summary('W1', 'E2', +5, 29, +10, 87)]
c1j2_tri = {'before': triangle(window_map('E1', 'W1', 0, 42, 57), window_map('W1', 'E2', 5, 29, 57),
                               window_map('E1', 'E2', 5, 29, 50)),
            'after': triangle(window_map('E1', 'W1', 2, 58, 78), window_map('W1', 'E2', 10, 60, 87),
                              window_map('E1', 'E2', 12, 53, 78))}

# 3. Cluster 2, earlier junction where E4 shifts against E5 (0 -> +1) and W4 (+1 -> +2).
c2j1 = [split_summary('E4', 'E5', 0, 29, +1, 68),
        split_summary('E4', 'W4', +1, 24, +2, 65)]
c2j1_w4e5_single_map = window_map('W4', 'E5', -1, 34, 67) is not None
c2j1_tri = {'before E4[29:43) (E4->W4 +1, W4->E5 -1 vs E4->E5 0)':
            triangle(window_map('E4', 'W4', 1, 29, 43), window_map('W4', 'E5', -1, 34, 67),
                     window_map('E4', 'E5', 0, 29, 43)),
            'after (E4->W4 +2, W4->E5 -1 vs E4->E5 +1)':
            triangle(window_map('E4', 'W4', 2, 46, 65), window_map('W4', 'E5', -1, 34, 67),
                     window_map('E4', 'E5', 1, 46, 68))}

result = {
    'experiment': 'N1133',
    'corpus_sha256': hashlib.sha256((ROOT / 'data/corpus.json').read_bytes()).hexdigest(),
    'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'literal_prefix_first_difference': prefix,
    'opening_tree_nodes': nodes,
    'cluster1_junction2_splits': c1j2,
    'cluster1_junction2_triangles': c1j2_tri,
    'cluster2_junction_E4_43_splits': c2j1,
    'cluster2_junction_E4_43_W4E5_single_map_W4_34_67': c2j1_w4e5_single_map,
    'cluster2_junction_E4_43_triangles': c2j1_tri,
    'cluster2_junction_W4_67': 'see experiments/w4_junction_step (N1132)',
}
print(json.dumps(result, indent=1))
