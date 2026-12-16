from reference import HERE,ROOT,load_corpus
from pathlib import Path
import hashlib,json
from collections import Counter
def lines(tag):
    return [l.split() for l in (HERE/tag).read_text().splitlines()]
cases={tuple(map(int,l[:3])) for l in lines('eyes.jobs')}
for filename in ('eyes.out','fused.out','fused2.out'):
    rows=lines(filename)
    assert len(rows)==188 and {tuple(map(int,l[:3])) for l in rows}==cases
ensured={tuple(map(int,l[:3])) for l in lines('fused2.out') if l[3]=='0'}
assert ensured=={(3,17,17),(4,11,11)}
allcontrols=sorted(HERE.glob('control*.known'))
window=lines('controls.out')
fork=lines('fork_controls.out')
assert len(window)==len(allcontrols)==32 and len(fork)==32*36
for n,(p,l) in enumerate(zip(allcontrols,window)):
    known=[''.join(r.split()) for r in p.read_text().splitlines()]
    ct=[list(map(int,l.split()[1:])) for l in p.with_suffix('.in').read_text().splitlines()]
    assert l[3]=='1' and len(l[7:])==9
    observed={}
    for row,oracle,allowed in zip(ct,known,l[7:]):
        assert len(row)==len(oracle)==len(allowed)
        for i,z in enumerate(oracle):
            assert int(allowed[i])>>int(z)&1
            prefix=tuple(row[:i+1])
            assert observed.setdefault(prefix,z)==z
    assert int(l[4])<=sum(int(x) for x in observed.values())<=int(l[5])
    for line in fork[36*n:36*n+36]:
        i,s,k,a,b,t,length,nodes=map(int,line[:8])
        for pidx,mask in [(a,line[8]),(b,line[9])]:
            assert all(int(q)>>int(known[pidx][t+j])&1 for j,q in enumerate(mask))
assert all(int(l[7])<=200000 for l in lines('fork8.out'))
assert len(lines('fork8.out'))==188*36
assert len(lines('fork_restrict.out'))==188*36
paths=[p for p in HERE.iterdir() if p.suffix in ('.py','.cpp','.in','.out','.jobs','.known','.mask','.json') and p.name not in ('result.json','registration.json')]+[ROOT/'data/corpus.json',ROOT/'experiments/r3_shared_prefix/fork.cpp',ROOT/'experiments/r3_prefix_tree/seeded.cpp']
(HERE/'result.json').write_text(json.dumps(dict(excluded=sorted(ensured),settings=188,controls=32,
    coordinates='zero-based header-inclusive half-open',sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))
