import hashlib
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,rows.values()))==1036
trace=list(zip(rows['E1'][33:50],rows['W1'][33:50],strict=True))
word=list(zip(rows['E1'][34:50],rows['W1'][34:50],strict=True))
f=dict(trace)
assert len(f)==len(set(y for _,y in trace))==14
assert all(f[x]==y for x,y in trace)
certificate=[dict(position=i,E1=rows['E1'][i],W1=rows['W1'][i]) for i in [38,39,36]]
assert certificate==[dict(position=38,E1=21,W1=21),
    dict(position=39,E1=70,W1=70),dict(position=36,E1=26,W1=20)]
census=Counter()
for a in range(1,83):
    for b in range(83):
        fixed=sum((a*x+b)%83==x for x in range(83))
        assert fixed==(83 if (a,b)==(1,0) else 0 if a==1 else 1)
        census[fixed]+=1
# General permutations are NOT excluded by the fixed-point observation.
p=list(range(83));p[26],p[20]=20,26
assert all(p[c['E1']]==c['W1'] for c in certificate)
# A complete 83-label permutation matching the ENTIRE word map, not just
# the three-cell obstruction. Swap entries of the identity image array.
completion=list(range(83))
swaps=[(51,26),(26,20),(65,54)]
for x,y in swaps:
    completion[x],completion[y]=completion[y],completion[x]
assert all(completion[x]==y for x,y in word)
assert sum(i!=x for i,x in enumerate(completion))==5
entry_completion=completion.copy()
entry_completion[40],entry_completion[25]=entry_completion[25],entry_completion[40]
assert all(entry_completion[x]==y for x,y in trace)
out=dict(coordinates='zero-based header-inclusive half-open',
    hashes={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in
        ['data/corpus.json','experiments/stutter_single_premise/PLAN.md',
         'experiments/stutter_single_premise/run.py']},
    entry_inclusive=dict(length=17,domain=len(f),fixed=sum(x==y for x,y in f.items())),
    word_only=dict(length=16,domain=len(dict(word)),
        fixed=sum(x==y for x,y in dict(word).items())),
    certificate=certificate,affine_fixed_point_census=dict(census),
    counterexample_transposition=[20,26],
    full_word_completion=completion,word_completion_swaps=swaps,
    full_entry_completion=entry_completion,entry_extra_swap=[40,25])
(HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
