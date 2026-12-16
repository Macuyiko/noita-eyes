from run import HERE, load_corpus, label_domains, hall
import hashlib
import json
import random
from itertools import combinations

raw = load_corpus()
rows = [r[1:] for r in raw.values()]
assert [(len(r),*r) for r in rows] == [tuple(map(int,l.split())) for l in (HERE/'eyes.in').read_text().splitlines()]
read = lambda tag: [l.split() for l in (HERE/tag).read_text().splitlines()]
data = read('max.out')
assert sorted(data) == sorted(read('reference.out'))
jobs = {(int(k),int(s),*map(int,p.split(','))) for k,s,n,left,*ps in data for p in ps}
assert len(jobs) == sum(int(v[3]) for v in data)
assert all(len(v[4:])==int(v[3]) for v in data)
coupled = read('max_coupled.out')
assert len(coupled)==len(jobs) and {(tuple(map(int,r[:4]))) for r in coupled}==jobs
assert {r[-1] for r in coupled}=={'0'}
tallies = {(int(k),int(s)):int(n) for k,s,n,*_ in data}
expect = {}
rng = random.Random(105201)
controls = []
for s in range(1,83):
    legal_normal = max(k for k in range(1,84) if all((h-s)%83>=k for h in range(1,k)))
    assert legal_normal==min(s,84-s)
    for a,b in combinations(range(83),2):
        G = [(i+s)%83 for i in range(83)]
        G[a],G[b] = G[b],G[a]
        width = min(legal_normal,G.index(0))
        if width:
            key = (width,s)
            expect[key]=expect.get(key,0)+1
assert all(tallies[k]==n for k,n in expect.items()) and sum(tallies.values())==sum(expect.values())

# Recoverable scope check for arbitrary pairs with every panel length.
def save(tag, seq, job):
    (HERE/(tag+'.in')).write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in seq))
    k,s,a,b = job
    (HERE/(tag+'.jobs')).write_text(f'{k} {s} 1 1 {a},{b}\n')

for idx, (k,s,a,b) in enumerate(sorted(jobs)[::250]):
    deck = rng.sample(range(83),83)
    words = [[rng.randrange(k) for _ in r] for r in rows]
    seq = []
    for word in words:
        p = deck[:]
        out = []
        for h in word:
            out.append(p[h])
            old = p
            p = [old[(x+s)%83] for x in range(83)]
            if h==0:
                p[a],p[b]=p[b],p[a]
        seq.append(out)
    tag='plant'+str(idx)
    save(tag,seq,(k,s,a,b))
    controls.append(dict(tag=tag,key=hashlib.sha256(bytes(deck)).hexdigest(), word=hashlib.sha256(bytes(sum(words,[]))).hexdigest()))
(HERE/'control.json').write_text(json.dumps(controls,indent=2))
print(sum(expect.values()),len(jobs),len(controls))
