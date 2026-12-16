"""Replay candidate head sets and extract a necessary clause for distance seven."""
from hashlib import sha256
import json
from itertools import combinations
from pathlib import Path
from stride_heads import ROOT, tester, cut_failure, tree_check, prefix_tree

source = ROOT/'data/corpus.json'
keys = Path(__file__).with_name('irregular_shared_heads.json')
panels = json.loads(source.read_bytes())['full']
candidates = json.loads(keys.read_bytes())['results']
checks = []
for d,data in candidates.items():
    for start,fit in enumerate(data['frames']):
        if fit['status'] != 'SAT':
            continue
        rows = [r[start:] for r in panels.values()]
        mask = sum(1<<h for h in fit['heads'])
        record = dict(d=int(d),start=start,heads=fit['heads'],
                      paths=tester(rows,83,int(d))(mask))
        if record['paths'] == 'survives':
            record.update(cut=cut_failure(rows,83,int(d),mask),
                          tree=tree_check(rows,83,int(d),mask))
        checks.append(record)


def allows(tree,heads):
    full = (1<<83)-1
    states = [full]*len(tree)
    for v in reversed(range(len(tree))):
        for value,w in tree[v].items():
            m = states[w]
            m = ((m<<1)&full)|(m>>82)
            if m&129:
                m |= 129  # swap endpoints 0 and 7
            states[v] &= m & (heads if value==80 else full)
    return bool(states[0])


mask = sum(1<<x for x in candidates['7']['frames'][1]['heads'])
for size in range(1,10):
    for names in combinations(panels,size):
        tree = prefix_tree([panels[name][1:] for name in names])
        if not allows(tree,mask):
            break
    else:
        continue
    break
assert not allows(tree,mask)
for h in range(83):
    larger = mask|(1<<h)
    if not allows(tree,larger):
        mask = larger
clause = [x for x in range(83) if not mask>>x&1]
assert all(allows(tree,mask|(1<<x)) for x in clause)
out = dict(checks=checks,panels=names,required_one_of=clause,label=80,distance=7,
           coords='common reset at raw1 for clause; all panels previously exposed',
           hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (keys,source,Path(__file__))})
Path(__file__).with_suffix('.json').write_text(json.dumps(out))
print(names,clause)
