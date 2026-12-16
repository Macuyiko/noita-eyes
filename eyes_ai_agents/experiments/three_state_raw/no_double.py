import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,rows.values()))==1036
occ={}
for n,row in rows.items():
    for i,(a,b) in enumerate(zip(row,row[1:])):
        assert a!=b
        occ.setdefault(tuple(sorted((a,b))),[n,i,a,b])
clique=next(q for q in itertools.combinations(range(83),4) if all(
    e in occ for e in itertools.combinations(q,2)))
counts={};counterexample=None
for h in range(1,5):
    patterns=[]
    for mask in range(1,1<<h):
        dom=[s for s in range(h) if mask>>s&1]
        outside=[s for s in range(h) if not mask>>s&1]
        for images in itertools.product(outside,repeat=len(dom)):
            if h<=3:assert len(set(images))==1
            elif len(set(images))>1 and counterexample is None:
                counterexample=dict(states=h,domain=dom,images=list(images))
            patterns.append([dom,list(images)])
    counts[h]=len(patterns)
out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
    ['data/corpus.json','experiments/three_state_raw/NO_DOUBLE_ADDENDUM.md',
     'experiments/three_state_raw/no_double.py']},
    clique=list(clique),pair_witnesses=[dict(pair=list(e),occurrence=occ[e])
    for e in itertools.combinations(clique,2)],
    allowed_partial_function_counts=counts,H4_nonconstant_example=counterexample)
(HERE/'no_double.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
