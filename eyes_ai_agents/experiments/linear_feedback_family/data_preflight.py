"""Input/codec check before any language fits; no GPU or fitter imports."""
import random
from common import *
prep=read(OUT/'preparation.json');raw=[read(ROOT/'data/corpus.json')['full'][n] for n in NAMES];count=0
for a in range(83):
    rng=random.Random(123000+a);codes=[[rng.randrange(83) for _ in range(n)] for n in [1,2,3,99,137]];rows=[]
    for z in codes:
        previous=0;r=[]
        for x in z:previous=(x+a*previous)%83;r.append(previous)
        rows.append(r)
    assert codec(rows,a)==codes;count+=sum(map(len,rows))
# Every nonzero current coefficient reduces to one tested feedback coefficient.
gauge=0
for alpha in range(1,83):
    inv=pow(alpha,-1,83)
    for beta in range(83):
        a=(-beta*inv)%83
        for x,y in [(0,0),(0,82),(82,0),(17,31),(82,82)]:
            assert (alpha*x+beta*y)%83==alpha*((x-a*y)%83)%83;gauge+=1
controls=read(ROOT/'experiments/factoradic_walk/results/report.json')['controls']
for control in controls:
    rows=control['rows'];forward={};inverse={}
    for r,s in zip(raw,rows):
        assert len(r)==len(s) and r[0]==s[0]
        for x,y in zip(r,s):
            assert forward.setdefault(x,y)==y and inverse.setdefault(y,x)==x
    assert len(forward)==len(inverse)==83 and forward[66]==66 and forward[5]==5
plants=0
for mode in MODES:
    for i in range(2):
        folder=OUT/mode/f'plant{i}';s=read(folder/'source.json');d=read(folder/'input.json');z=codec(s['raw_rows'],s['coefficient'])
        assert z==s['codes'] and [[s['mapping'][v] for v in r] for r in z]==s['plain']
        assert list(map(len,s['raw_rows']))==prep['lengths'] and len(s['mapping'])==83 and all(x!=y for r in s['raw_rows'] for x,y in zip(r,r[1:]))
        assert d['raw_prefixes']==[r[:c] for r,c in zip(s['raw_rows'],prep['cuts'])]
        assert not any(k in d for k in ['coefficient','mapping','plain','suffix']);plants+=1036
assert not list(OUT.glob('*/plant*/result.json'))
save(OUT/'data_preflight.json',dict(status='PASS_INPUTS_ONLY_NOT_RECOVERY',codec_cells=count,gauge_equalities=gauge,known_source_cells=plants,global_controls=16,preparation_sha256=sha(OUT/'preparation.json'),code_sha256=sha(__file__)))
print('Input preflight PASS:',count,'codec cells;',gauge,'gauge equalities;',plants,'known source cells.')
