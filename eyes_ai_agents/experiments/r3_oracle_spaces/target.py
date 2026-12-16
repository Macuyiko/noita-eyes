from run import HERE,ROOT,load_corpus
from pathlib import Path
old=ROOT/'experiments/r3_prefix_tree'
dead={tuple(map(int,l.split()[:3])) for f in ('eyes28.out','seed28.out') for l in (old/f).read_text().splitlines() if l.split()[3]=='0'}
jobs=[l for l in (old/'eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:3])) not in dead]
assert len(jobs)==188
(HERE/'eyes.jobs').write_text('\n'.join(jobs))
(HERE/'eyes.in').write_bytes((old/'eyes.in').read_bytes())
groups={frozenset([i]) for i in range(83)}
groups.add(frozenset([0,27]))
for d in (1,5,25):
    for mask in range(1,31):
        g=frozenset(i for i in range(83) if mask>>(i//d%5)&1)
        if 0<len(g)<83:groups.add(g)
groups=sorted(sorted(g) for g in groups)
(HERE/'masks.in').write_text('\n'.join(' '.join(map(str,[len(g),*g])) for g in groups))
print(len(groups))
