"""Descriptive census; conditional uniform-placement arithmetic, not a cipher null."""
import hashlib,itertools,json,math
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
cp=R/'data/corpus.json';raw=cp.read_bytes()
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
rows=json.loads(raw)['full'];lengths=[len(a) for a in rows.values()];assert sum(lengths)==1036
counters=[Counter(row) for row in rows.values()]
unique=[v for v in range(83) if all(c[v]<=1 for c in counters)]
assert unique==[v for v in range(83) if all(row.count(v)<=1 for row in rows.values())]==[0,27]
records=[]
for value in [0,27]:
    positions={n:[i for i,c in enumerate(row) if c==value] for n,row in rows.items()}
    count=sum(map(len,positions.values()));dp=[1]+[0]*count
    for length in lengths:
        for k in range(count,0,-1):dp[k]+=dp[k-1]*length
    # Independent direct enumeration of the panel subsets.
    numerator=sum(math.prod(group) for group in itertools.combinations(lengths,count))
    assert numerator==dp[count]
    denominator=math.comb(sum(lengths),count)
    records.append(dict(symbol=value,total=count,positions=positions,conditional_distinct_panel_numerator=numerator,conditional_denominator=denominator,conditional_probability=numerator/denominator))
result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),coordinates='zero-based header-inclusive positions',at_most_once_in_each_panel=unique,records=records,interpretation='Retrospective descriptive check. Conditional on observed total count, uniformly select that many distinct positions from all 1036. This does not preserve cipher structure or establish a significance level for the actual puzzle. No key, source or special-token role inferred.')
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
