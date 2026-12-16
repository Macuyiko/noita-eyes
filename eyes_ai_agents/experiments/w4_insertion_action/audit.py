from pathlib import Path
from check import HERE,ROOT,load_corpus
from random import Random
import json,hashlib
r=json.loads((HERE/'result.json').read_text())
c=load_corpus();before=list(zip(c['E5'][33:66],c['W4'][34:67]));after=list(zip(c['E5'][66:99],c['W4'][68:101]))
expected={(x,y) for a,x in before for b,y in after if a==b}
given={(a,b) for row in r['paths'] for a,b in zip(row,row[1:])}
assert expected==given
rng=Random(106602)
for _ in range(24):
    n=83
    # Simulate two arbitrary initial decks and common updates before and
    # after applying a single extra fixed update in the first branch.
    left=rng.sample(range(n),n);right=rng.sample(range(n),n)
    comparison0={right[i]:left[i] for i in range(n)}
    ins=rng.sample(range(n),n)
    observed={left[x]:left[ins[x]] for x in range(n)}
    left=[left[i] for i in ins]
    shuffle=rng.sample(range(n),n)
    left=[left[i] for i in shuffle];right=[right[i] for i in shuffle]
    comparison1={right[i]:left[i] for i in range(n)}
    assert {comparison0[x]:comparison1[x] for x in range(n)}==observed
artifacts=[HERE/'result.json',HERE/'check.py',Path(__file__),ROOT/'data/corpus.json']
(HERE/'audit.json').write_text(json.dumps(dict(controls=24,verified=sorted(expected),
    sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in artifacts}),indent=2))

