"""N1132: relabeling changes at the W4[67] junction, seen from all three Cluster-2 pairs.

Descriptive, retrospective (all data previously exposed). No cipher, alphabet,
language or plaintext assumption. Coordinates: zero-based, header-inclusive,
half-open intervals on data/corpus.json.
"""
import hashlib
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
    """Partial bijection A[i] -> B[i+d] over A[lo:hi), or None on conflict."""
    A, B = C[a], C[b]
    f, g = {}, {}
    for i in range(lo, hi):
        x, y = A[i], B[i + d]
        if f.get(x, y) != y or g.get(y, x) != x:
            return None
        f[x], g[y] = y, x
    return f


def two_piece_splits(a, b, d1, d2, lo, hi, max_gap=3):
    """All (end1, start2) with A[lo:end1)@d1 and A[start2:hi)@d2 both bijective."""
    out = []
    for end1 in range(lo + 1, hi):
        for start2 in range(end1, min(hi, end1 + max_gap + 1)):
            f1, f2 = window_map(a, b, d1, lo, end1), window_map(a, b, d2, start2, hi)
            if f1 is not None and f2 is not None:
                shared = sorted(set(f1) & set(f2))
                out.append({'end1': end1, 'start2': start2, 'shared_labels': len(shared),
                            'same_partner': [x for x in shared if f1[x] == f2[x]]})
    return out


def inv(f):
    return {v: k for k, v in f.items()}


def compose(f, g):
    return {x: g[f[x]] for x in f if f[x] in g}


# Pair regimes (A-side intervals), from N1056 and the maximal-window census.
REGIMES = {
    'E4/E5': ('E4', 'E5', +1, +1, 46, 98),
    'W4/E5': ('W4', 'E5', -1, -2, 34, 101),
    'E4/W4': ('E4', 'W4', +2, +3, 46, 102),
}

result = {
    'experiment': 'N1132',
    'corpus_sha256': hashlib.sha256((ROOT / 'data/corpus.json').read_bytes()).hexdigest(),
    'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'coordinates': 'zero-based, header-inclusive, half-open; A-side positions',
    'single_map_over_union': {},
    'two_piece_splits': {},
}
for key, (a, b, d1, d2, lo, hi) in REGIMES.items():
    result['single_map_over_union'][key] = (d1 == d2 and window_map(a, b, d1, lo, hi) is not None)
    result['two_piece_splits'][key] = two_piece_splits(a, b, d1, d2, lo, hi)

# N1056 Part B.3 phrase "E4[49:90) ~ E5[50:91) remaining at shift +1"
result['n1056_E4_49_90_single_map'] = window_map('E4', 'E5', +1, 49, 90) is not None
e4, e5 = C['E4'], C['E5']
result['E4E5_conflict_example'] = {'E4[56]': e4[56], 'E5[57]': e5[57], 'E4[68]': e4[68], 'E5[69]': e5[69]}

# Regime maps at the unique/earliest forced split points.
M1 = window_map('W4', 'E5', -1, 34, 67)
M2 = window_map('W4', 'E5', -2, 68, 101)
N1 = window_map('E4', 'W4', +2, 46, 65)
N2 = window_map('E4', 'W4', +3, 68, 102)
K1 = window_map('E4', 'E5', +1, 46, 68)
K3 = window_map('E4', 'E5', +1, 68, 98)
assert None not in (M1, M2, N1, N2, K1, K3)

# W4 label before -> W4 label after with the same partner label.
tau_via_E5 = {x: inv(M2)[M1[x]] for x in M1 if M1[x] in inv(M2)}
tau_via_E4 = {N1[y]: N2[y] for y in N1 if y in N2}
common = sorted(set(tau_via_E5) & set(tau_via_E4))
result['step_relabeling'] = {
    'via_E5': {str(k): v for k, v in sorted(tau_via_E5.items())},
    'via_E4': {str(k): v for k, v in sorted(tau_via_E4.items())},
    'common_domain': common,
    'agree': [x for x in common if tau_via_E5[x] == tau_via_E4[x]],
    'note': 'Agreement on the common domain is implied by the two triangle closures '
            'plus K1/K3 agreeing on the linking E4 label; it is not independent evidence.',
}


def triangle(N, M, K):
    T = compose(N, M)
    shared = set(T) & set(K)
    return {'shared': len(shared), 'agree': sum(T[x] == K[x] for x in shared)}


result['triangles'] = {'before (N1,M1 vs K1)': triangle(N1, M1, K1),
                       'after (N2,M2 vs K3)': triangle(N2, M2, K3)}
shared_K = sorted(set(K1) & set(K3))
result['E4E5_K1_vs_K3'] = {'shared_E4_labels': shared_K,
                          'same_partner': [x for x in shared_K if K1[x] == K3[x]]}

print(json.dumps(result, indent=1))
