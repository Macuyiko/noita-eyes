from inputs import HERE,ROOT,load_corpus,maps,write
from collections import Counter
import hashlib,json

def read(name):
    return [tuple(map(int,l.split())) for l in (HERE/name).read_text().splitlines()]

raw=load_corpus()
assert read('eyes.in')==[(len(r)-1,*r[1:]) for r in raw.values()]
assert sorted(read('eyes.out'))==sorted(read('reverse.out'))
jobs=read('eyes.jobs')
assert {j[:3] for j in jobs}=={j[:3] for j in read('eyes.out')}
assert len(jobs)==409
for i,s,k,*G in jobs:
    assert G==maps(s)[i]
    def legal(w):
        return G.index(0)>=w and all((h-s)%83>=w for h in range(1,w))
    assert legal(k) and not legal(k+1)
counts=Counter((i,v) for i,s,k,v in read('eyes.out'))
original={(i,s,k) for i,s,k,v in read('eyes.out') if v}
assert original=={j[:3] for j in read('fork.jobs')}=={j[:3] for j in read('fork.out')}=={j[:3] for j in read('two.out')}
dead={j[:3] for j in read('two.out') if not j[3]}
assert dead=={(1,62,21)}=={j[:3] for j in read('literal.out') if not j[3]}
assert all(n==len(set(positions)) and n>0 and all(0<=p<k for p in positions) for i,s,k,n,*positions in read('fork.out'))
assert all((h<=k)==((i,s,k) in original) for i,s,k,h in read('frontier.out'))
assert read('plants.out')==read('two_plants.out')
assert len(read('plants.out'))==20 and all(j[-1] for j in read('plants.out'))
# Reproduce certificates immediately below each frontier and recheck its survivors.
base={j[:3]:j[3:] for j in jobs}
checks=[]
for i,s,k,h in read('frontier.out'):
    checks.append((i,s,h-1,*base[i,s,k]))
    if h<=k:checks.append((i,s,h,*base[i,s,k]))
write(HERE/'frontier_check.jobs',checks)
(HERE/'frontier_check.in').write_bytes((HERE/'eyes.in').read_bytes())
