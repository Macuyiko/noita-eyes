"""Single fixed framing check described in ZERO_CUT_PLAN.md."""
import hashlib
import itertools
import json
from pathlib import Path

P = Path(__file__).resolve().parent
R = P.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def rotate_after_zero(a):
    assert a.count(0) == 1
    k = a.index(0) + 1
    return a[k:] + a[:k]

def common(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b))

assert rotate_after_zero([3, 4, 0, 1, 2]) == [1, 2, 3, 4, 0]
assert rotate_after_zero([2, 3, 4, 0, 1]) == [1, 2, 3, 4, 0]
assert common([1, 2], [1, 3]) == 1
data = json.loads((R / 'data/corpus.json').read_text())
full = data['full']
assert sum(map(len, full.values())) == 1036
eligible = [n for n in data['names'] if 0 in full[n]]
assert all(full[n].count(0) == 1 for n in eligible)
cuts = {n: full[n].index(0) for n in eligible}
rot = {n: rotate_after_zero(full[n]) for n in eligible}
pairs = []
for a, b in itertools.combinations(eligible, 2):
    # Forward excludes the final zero; backward excludes zero before reversing.
    f = common(rot[a][:-1], rot[b][:-1])
    back = common(rot[a][:-1][::-1], rot[b][:-1][::-1])
    pairs.append(dict(a=a, b=b, after=f, before=back,
        after_crosses_boundary=f > min(len(full[a])-cuts[a]-1,
                                        len(full[b])-cuts[b]-1),
        before_crosses_boundary=back > min(cuts[a], cuts[b]),
        original_common_prefix=common(full[a], full[b])))
out = dict(coordinates='zero-based, header-inclusive; runs are counts excluding marker',
    corpus_sha256=sha(R/'data/corpus.json'), code_sha256=sha(Path(__file__)),
    plan_sha256=sha(P/'ZERO_CUT_PLAN.md'), key='none',
    eligible={n:dict(length=len(full[n]), zero=cuts[n],
                    after=rot[n][:8], before=rot[n][-9:-1]) for n in eligible},
    missing=[n for n in data['names'] if n not in eligible], pairs=pairs,
    common_first_after=sorted({rot[n][0] for n in eligible}),
    scope='Descriptive literal framing only; fully exposed corpus, no fit or significance.')
(P/'zero_cut.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps(out, indent=2))
