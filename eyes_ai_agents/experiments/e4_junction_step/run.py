"""N1134: N1066-style update arrows at the Cluster-2 E4 junction (E4 one cell short).

Conditional premise (hypothesis, not observation): E4/E5 flanks are equal-update
passages with E5 (and W4) taking exactly one extra right update between them.
Then each E4 label seen on both flanks gives an arrow from its upstream partner
to its downstream partner; a moved arrow is a label the extra update moved
(conjugated by the deck). Retrospective; zero-based, header-inclusive, half-open.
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
    A, B = C[a], C[b]
    f, g = {}, {}
    for i in range(lo, hi):
        x, y = A[i], B[i + d]
        if f.get(x, y) != y or g.get(y, x) != x:
            return None
        f[x], g[y] = y, x
    return f


def scan(partner, d1, d2, hi):
    rows = []
    for lo in range(21, 30):
        for end1 in range(lo + 4, 60):
            before = window_map('E4', partner, d1, lo, end1)
            if before is None:
                continue
            for start2 in range(end1, end1 + 9):
                after = window_map('E4', partner, d2, start2, hi)
                if after is None:
                    continue
                arr = {before[x]: after[x] for x in set(before) & set(after)}
                moved = {u: v for u, v in arr.items() if u != v}
                rows.append({'lo': lo, 'end1': end1, 'start2': start2, 'arrows': len(arr),
                             'moved_arrows': len(moved), 'moved_labels': len(set(moved) | set(moved.values())),
                             'arrow_list': sorted(arr.items())})
    best = max(r['arrows'] for r in rows)
    top = [r for r in rows if r['arrows'] == best]
    return {'feasible_splits': len(rows), 'max_arrows': best,
            'min_moved_at_max': min(r['moved_arrows'] for r in top),
            'min_moved_any_split_ge5': min(r['moved_arrows'] for r in rows if r['arrows'] >= 5),
            'example': top[0]}


result = {
    'experiment': 'N1134',
    'corpus_sha256': hashlib.sha256((ROOT / 'data/corpus.json').read_bytes()).hexdigest(),
    'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'E5_side (E4->E5 0 then +1, flank end E4[68))': scan('E5', 0, 1, 68),
    'W4_side (E4->W4 +1 then +2, flank end E4[65))': scan('W4', 1, 2, 65),
}
print(json.dumps(result, indent=1))
