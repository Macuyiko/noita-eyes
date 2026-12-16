from collections import Counter
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
key=json.loads((HERE/'counterexample_key.json').read_bytes());heads={p[0]:name for name,p in key.items()}
assert len(heads)==3 and 0 not in heads
for p in key.values():
    assert sorted(p)==list(range(83)) and all(i!=v for i,v in enumerate(p))
    seen=set();i=0
    while i not in seen:seen.add(i);i=p[i]
    assert i==0 and len(seen)==83
both_states=[]
for word,out in zip(r['counterexample']['words'],r['counterexample']['outputs']):
    positions=list(range(83));decoded=[];states=[]
    for c in out:
        name=heads[positions[c]];decoded.append(name)
        inv=[key[name].index(i) for i in range(83)]
        positions=[inv[pos] for pos in positions];assert positions[c]==0;states.append(positions[:])
    assert decoded==word
    both_states.append(states)
    for name in reversed(word):positions=[key[name][pos] for pos in positions]
    assert positions==list(range(83))
differences=[sum(x!=y for x,y in zip(a,b)) for a,b in zip(*both_states)]
assert differences==r['counterexample']['hidden_state_differences']==[3]*14
assert r['counterexample']['outputs'][0][1:]==r['counterexample']['outputs'][1][1:]
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
assert [rows['W1'][46],rows['E2'][51],rows['E4'][101],rows['W4'][104]]==[13,63,13,60]
assert [rows['E4'][80],rows['W4'][83],rows['W1'][49],rows['E2'][54]]==[63,31,49,31]
assert r['commuting_square']==dict(left=[63,13,60],right=[63,31,49])
for count in r['period_pairs']:
    d=count['period'];start=count['start_raw'];total=0
    for row in rows.values():
        bins=Counter(i%d for i in range(len(row)-start))
        total+=sum(v*(v-1)//2 for v in bins.values())
    assert total==count['eligible_pairs']
assert next(c['eligible_pairs'] for c in r['period_pairs'] if c['period']==137 and c['start_raw']==0)==0
out=dict(result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
