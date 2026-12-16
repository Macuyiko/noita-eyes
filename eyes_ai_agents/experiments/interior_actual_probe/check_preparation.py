"""Independent literal control-admission checks before actual N82 fitting."""
import collections
import hashlib
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()

raw=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(raw)
prep=json.loads((HERE/'results/preparation.json').read_text())
assert sha(ROOT/'data/corpus.json')==prep['corpus_sha256']
assert sha(ROOT/'results/conditional_gap.json')==prep['source_pin_sha256']
original=json.loads((ROOT/'results/conditional_gap.json').read_text())['mask_fixed_indices']
fixed={n:set(v)|{0,1,2} for n,v in original.items()}
for a,s,b,t,n in [('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]:
    fixed[a]|=set(range(s,s+n));fixed[b]|=set(range(t,t+n))
assert {n:sorted(v) for n,v in fixed.items()}==prep['fixed'] and sum(map(len,fixed.values()))==543
assert sum(map(len,raw.values()))==1036 and sum(len(v)-10 for v in raw.values())==946
assert [c['index'] for c in prep['controls']]==list(range(16))
counts=[]
for c in prep['controls']:
    rng=random.Random(int.from_bytes(hashlib.sha256(f'N82|20261030|control|{c["index"]}'.encode()).digest()[:8],'big'))
    for name in names:
        left,right=raw[name],c['raw'][name];p=c['permutations'][name]
        assert len(left)==len(right) and sorted(p)==list(range(83))
        assert right==[p[x] for x in left]
        assert all(left[j]==right[j] for j in fixed[name])
        old,new=2*len(left)//3,len(left)-10
        A=[collections.Counter(left[:old]),collections.Counter(left[old:new]),collections.Counter(left[new:])]
        B=[collections.Counter(right[:old]),collections.Counter(right[old:new]),collections.Counter(right[new:])]
        assert A==B and collections.Counter(left)==collections.Counter(right)
        assert all(a!=b for a,b in zip(right,right[1:]))
        groups={};forbidden={left[j] for j in fixed[name]}
        for x in range(83):
            if x not in forbidden:groups.setdefault(tuple(v[x] for v in A),[]).append(x)
        expected=list(range(83))
        for _,members in sorted(groups.items()):
            for x,y in zip(members,rng.sample(members,len(members))):expected[x]=y
        assert expected==p
    changed=sum(a!=b for n in names for a,b in zip(raw[n],c['raw'][n]))
    assert changed==c['changed_cells'] and changed>0
    mapping={};reverse={};global_equiv=True
    for n in names:
        for a,b in zip(raw[n],c['raw'][n]):
            if (a in mapping and mapping[a]!=b) or (b in reverse and reverse[b]!=a):global_equiv=False
            mapping[a]=b;reverse[b]=a
    assert global_equiv==c['global_renaming_equivalent'] and global_equiv is False
    assert digest(c['raw'])==c['raw_sha256'];counts.append(changed)
assert len({c['raw_sha256'] for c in prep['controls']})==prep['unique_raw_controls']==16
report={'status':'PASS','controls':16,'unique':16,'changed_min':min(counts),'changed_max':max(counts),
        'pinned_cells':543,'full_cells':1036,'training_cells':946,'suffix_cells':90,
        'preparation_sha256':sha(HERE/'results/preparation.json'),'checker_sha256':sha(__file__),
        'scope':'Seeded literal counts, permutations, fixed headers/motifs/windows and non-global transforms; no cipher or significance test.'}
with (HERE/'results/preparation_audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
print(json.dumps(report,sort_keys=True))
