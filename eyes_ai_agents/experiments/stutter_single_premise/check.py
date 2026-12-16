"""Independent certificate replay without producer imports."""
import hashlib
import json
from pathlib import Path
here=Path(__file__).resolve().parent;root=here.parents[1]
r=json.loads((here/'result.json').read_bytes())
for p,h in r['hashes'].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
c=json.loads((root/'data/corpus.json').read_bytes())['full']
assert sum(map(len,c.values()))==1036
for cell in r['certificate']:
    assert [c[n][cell['position']] for n in ['E1','W1']]==[cell['E1'],cell['W1']]
u,v,w=r['certificate']
assert u['E1']==u['W1'] and v['E1']==v['W1'] and u['E1']!=v['E1']
assert w['E1']!=w['W1']
# In F83 any distinct coordinates for the two fixed labels force a=1,b=0.
# This checks ALL ordered coordinate assignments, not just numerical raw labels.
cases=0
for x in range(83):
    for y in range(83):
        if x==y:continue
        slope=((y-x)*pow(y-x,-1,83))%83
        intercept=(x-slope*x)%83
        assert (slope,intercept)==(1,0)
        cases+=1
assert cases==6806
assert r['affine_fixed_point_census']=={'0':82,'1':6723,'83':1}
for s,k in [(33,'full_entry_completion'),(34,'full_word_completion')]:
    perm=r[k]
    assert sorted(perm)==list(range(83))
    assert all(perm[c['E1'][i]]==c['W1'][i] for i in range(s,50))
    assert sum(i!=v for i,v in enumerate(perm))==(7 if s==33 else 5)
    # Independent inverse-position replay of the saved elementary swaps.
    inv=list(range(83))
    swaps=r['word_completion_swaps']+([r['entry_extra_swap']] if s==33 else [])
    for x,y in swaps:
        inv=[y if v==x else x if v==y else v for v in inv]
    assert all(perm[inv[v]]==v for v in range(83))
trans=list(range(83));trans[20],trans[26]=26,20
assert all(trans[t['E1']]==t['W1'] for t in r['certificate'])
for s,e,k in [(33,50,'entry_inclusive'),(34,50,'word_only')]:
    pairs=set(zip(c['E1'][s:e],c['W1'][s:e]))
    assert len(pairs)==r[k]['domain']
    assert sum(x==y for x,y in pairs)==r[k]['fixed']
print('PASS: raw three-cell certificate; all 6806 distinct fixed-point chart assignments; counts and scope negative')
