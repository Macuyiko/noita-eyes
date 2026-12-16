"""Separate pairwise-equality audit; does not import the producer."""
import hashlib
import json
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
r=json.loads((here/'result.json').read_bytes())
for p,h in r['hashes'].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
rows=json.loads((root/'data/corpus.json').read_bytes())['full']
assert sum(map(len,rows.values()))==1036
a,b=rows['W1'][29:57],rows['E2'][34:62]
assert all((a[i]==a[j])==(b[i]==b[j]) for i in range(28) for j in range(28))
assert len(set(a))==len(set(b))==21
core=set(zip(a[5:21],b[5:21]))
assert len(core)==13
for c in r['cells']:
    k=c['offset']
    assert c['values']==[a[k],b[k]]
    expected='core' if 5<=k<21 else 'hit' if (a[k],b[k]) in core else 'new'
    assert c['classification']==expected
    expected_prev=max((i for i in range(k) if a[i]==a[k]),default=None)
    assert c['previous_offset']==expected_prev
for c in r['boundary_tests']+r['copied_comparisons']:
    n,i,e=c['left']; m,j,f=c['right']
    x,y=rows[n][i:e],rows[m][j:f]
    bad=next((k for k in range(len(x)) if any(
        (x[k]==x[t])!=(y[k]==y[t]) for t in range(k))),None)
    assert bad==c['first_conflict_offset']
# Independently reconstruct coordinate triples from paired raw row lengths.
import re
rawrows={}; name=None
for line in (root/'data/raw/messages.txt').read_text(encoding='utf-8').splitlines():
    h=re.fullmatch(r'Message \d+ \((East|West) (\d+)\)',line.strip())
    if h:
        name=h[1][0]+h[2]; rawrows[name]=[]
    elif name and re.fullmatch('[0-4]+5',line.strip()):
        rawrows[name].append(line.strip()[:-1])
    elif not line.strip():
        name=None
for name in ['W1','E2']:
    coords=[]
    for row in range(0,len(rawrows[name]),2):
        top,bottom=rawrows[name][row:row+2]
        for k in range((len(top)+len(bottom))//3):
            c=k//2*3
            coords.append([[row,c],[row,c+1],[row+1,c]] if k%2==0 else
                [[row+1,c+2],[row+1,c+1],[row,c+2]])
    for cell in r['cells']:
        assert coords[cell[name]]==cell[name+'_glyphs']
print('PASS: 784 pairwise equalities, flank classifications, six boundary/copy comparisons, 168 glyph coordinates')
