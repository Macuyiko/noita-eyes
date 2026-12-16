"""Standalone replay of common-start key and contradiction at full coverage."""
from pathlib import Path
from hashlib import sha256
import json
from collections import Counter
p=Path(__file__)
src=p.parent.parent/'data/corpus.json'
witness=p.with_name('rotation_common_compare.json')
doc=json.loads(witness.read_bytes())
key=doc['key']
assert sha256(json.dumps(key).encode()).hexdigest()==doc['key_hash']
data=json.loads(src.read_bytes())['full']
assert len(key['rows'])==83 and all(sorted(a)==list(range(83)) for a in [key['deck']]+key['rows'])
move=[[row.index(i) for i in range(83)] for row in key['rows']]
used=set()
for k,row in data.items():
    slots=[key['deck'].index(i) for i in range(83)]
    encoded=[]
    for h in doc['inputs'][k]:
        used.add(h)
        encoded.append(slots.index(h))
        slots=[move[h][i] for i in slots]
    assert encoded==row
# Equal plaintext along a window keeps the relative label permutation fixed.
# At E2 raw39/W1 raw34/W1 raw64/E2 raw74 both routes end at E2 raw74.
windows={'H1':('E2',39,'E2',74,32),'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
assert all(list(w)==doc['windows'][name] for name,w in windows.items())
tables={};failed=[];counts=Counter()
for name,(a,i,b,j,n) in windows.items():
    pairs=list(zip(data[a][i:i+n],data[b][j:j+n]))
    tables[name]=dict(pairs)
    assert len(set(pairs))==len(tables[name])==len(set(tables[name].values()))
    for t,pair in enumerate(pairs):
        same=doc['inputs'][a][i+t]==doc['inputs'][b][j+t]
        counts['repeat' if pairs.count(pair)>1 else 'single']+=same
        if not same:failed.append([a,i+t,b,j+t])
assert failed==[['W1',33,'W1',63]]
assert tables['H5'][25]==3 and tables['H1'][61]==77
assert tables['W1S'][25]==23 and tables['H6'][23]==77
assert 3!=61
print(len(used),counts,failed)
files=[p,witness,src,p.with_name('rotation_cost_audit.json'),p.with_name('rotation_interior_cost.json')]
p.with_suffix('.json').write_text(json.dumps(dict(coordinates='raw zero-based header-inclusive common raw0',used=len(used),matched=counts,failed=failed,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
