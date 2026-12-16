"""Aggregate proved cases and recompute the reduction for two rows one swap apart.

A cycle of the base permutation containing neither endpoint is untouched by
the swap. All its labels advance identically. A guard therefore forbids reads
at neighboring time residues for each label on that cycle. If every cycle
contains an endpoint, either the base is a full cycle, or its two cycles are
merged into a full cycle by the swap. Name the full cycle the ordinary row
and number its positions along the cycle. Translating the origin then gives
one of the 41 unordered swap separations tested here.
"""
import json
from hashlib import sha256
from pathlib import Path
from itertools import permutations,combinations

here = Path(__file__).parent
corpus = here.parents[1]/'data/corpus.json'
rows = list(json.loads(corpus.read_bytes())['full'].values())
files = [corpus,Path(__file__)]


def load(name):
    p = here/(name+'.json')
    files.append(p)
    report = json.loads(p.read_bytes())
    for filename,digest in report['hashes'].items():
        path = next(x for x in (here/filename,here.parent/filename,corpus.parent/filename) if x.is_file())
        assert sha256(path.read_bytes()).hexdigest()==digest, (name,filename)
    return report['results']


cases = {}
for name in ('wheel_shared_scan','wheel_shared_sweep','wheel_joined_scan'):
    for key,v in load(name).items():
        if v['status']=='UNSAT':
            cases[tuple(map(int,key.split('/')))] = name
for s in (0,1):
    assert load('wheel_token_cnf')[f'{s}/0']['status']=='UNSAT'
    cases[7,s] = 'wheel_token_cnf'
for k,v in load('wheel_header_coupling').items():
    if v['status']=='UNSAT':
        cases[int(k),0] = 'wheel_header_coupling'
cubes = load('wheel_header_cubes')
assert len(cubes)==8
for d in (4,6):
    if all(cubes[f'{d}/{a}/{b}']['status']=='UNSAT' for a in range(2) for b in range(2)):
        assert (d,1) in cases
        cases[d,0] = 'wheel_header_cubes'
controls = load('wheel_forced_swap_controls')
assert set(map(int,controls))==set(range(1,42))
assert all(v['positive'] and v['wrong_class_unsat'] for v in controls.values())
edge = load('wheel_header_edge_controls')
assert all(edge[str(d)]['result']=='SAT' and edge[str(d)]['first_body_updates']==[0,1] for d in (4,6))

cycle_counts = {}
for s in (0,1):
    residues = [{t-s for row in rows for t in range(s,len(row)) if row[t]==c} for c in range(83)]
    counts = [sum(all((a-b-1)%m for a in v for b in v) for v in residues) for m in range(1,84)]
    assert all(eligible<m for m,eligible in enumerate(counts,1))
    cycle_counts[s] = counts


def cycles(row):
    left = set(range(len(row)))
    result = []
    while left:
        word = []
        x = min(left)
        while x in left:
            left.remove(x)
            word.append(x)
            x = row[x]
        result.append(word)
    return result


def small_oracle(n):
    tested = 0
    for p in permutations(range(n)):
        parts = cycles(p)
        for a,b in combinations(range(n),2):
            alt = list(p)
            alt[a],alt[b] = alt[b],alt[a]
            untouched = any(a not in word and b not in word for word in parts)
            if not untouched:
                full,other = (p,alt) if len(parts)==1 else (alt,p)
                word, = cycles(full)
                assert len(word)==n
                assert all(other[x]==full[b if x==a else a if x==b else x] for x in word)
                gap = abs(word.index(a)-word.index(b))
                assert 1<=min(gap,n-gap)<=n//2
            tested += 1
    return tested


missing = {s:[d for d in range(1,42) if (d,s) not in cases] for s in (0,1)}
out = dict(case_evidence={f'{d}/{s}':name for (d,s),name in sorted(cases.items())},
           remaining=missing,eligible_labels_on_cycle=cycle_counts,
           small_oracle={n:small_oracle(n) for n in (3,5,7)},
           coords='all nine, raw0:end and raw1:end; previously examined',
           hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
Path(__file__).with_suffix('.json').write_text(json.dumps(out))
print(len(cases),'excluded, remaining',missing)
