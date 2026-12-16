from pathlib import Path
import json,sys,hashlib
from functools import lru_cache
HERE=Path(__file__).resolve().parent
def run(s):
    fixture=json.loads((HERE/f'plant{s}.json').read_text())
    initial=fixture['key'];words=fixture['words']
    origin=[set(range(83)) for _ in range(83)]
    seen=[0]*83
    for w in words:
        d=list(range(83))
        for h in w:
            c=initial[d[h]]
            origin[c].intersection_update(d[:1] if h==0 else d[1:27])
            seen[c]+=1
            d=d[s:]+d[:s]
            if h==0:d[:27]=d[:27][::-1]
    inv={c:i for i,c in enumerate(initial)}
    # Exact edge support given one matching, by reachability along alternating cycles.
    reach=[sum(1<<q for q in origin[c]) for c in initial]
    for k in range(83):
        for p in range(83):
            if reach[p]>>k&1:reach[p]|=reach[k]
    pools=[{q for q in origin[c] if reach[q]>>inv[c]&1} for c in range(83)]
    assert all(inv[c] in slots for c,slots in enumerate(pools))
    left=set(range(83));ways=1
    while left:
        seed=min(left); labels=[seed];left.remove(seed);pool=set(pools[seed])
        for c in labels:
            pool.update(pools[c])
            for a in sorted(left):
                if pools[a]&pools[c]:
                    left.remove(a);labels.append(a)
        assert len(labels)==len(pool)
        bits={p:1<<i for i,p in enumerate(sorted(pool))}
        masks=sorted((sum(bits[p] for p in pools[c]) for c in labels),key=int.bit_count)
        assert len(masks)<=20
        @lru_cache(None)
        def total(have):
            i=have.bit_count()
            if i==len(masks):return 1
            return sum(total(have|b) for b in bits.values() if masks[i]&b and not have&b)
        ways*=total(0)
    return dict(keys=ways,ambiguous_labels=sum(len(p)>1 for p in pools),
                ambiguous_emissions=sum(seen[c] for c,p in enumerate(pools) if len(p)>1))
out={s:run(s) for s in (35,36,47,48)}
(HERE/'ambiguity.json').write_text(json.dumps(out,indent=2))
print(out)
