"""Exact root uncertainty on a physical plant after partial class schedules are revealed."""
from hashlib import sha256
import json
from pathlib import Path

from spun_joint_fit import ROOT,advance,decode,physical_rows,plant,spin


def allowed_from_matching(dom,owner):
    # Relative to any perfect matching, an unmatched assignment occurs
    # in a perfect matching iff it lies on an alternating cycle.
    n=len(owner)
    graph=[{owner[s] for s in slots} for slots in dom]
    reach=[]
    for i in range(n):
        reached={i}
        queue=[i]
        for u in queue:
            for v in graph[u]-reached:
                reached.add(v)
                queue.append(v)
        reach.append(reached)
    return [{s for s in slots if x in reach[owner[s]]} for x,slots in enumerate(dom)]


def main():
    raw=(ROOT/'data/corpus.json').read_bytes()
    d=json.loads(raw)
    data=[d['full'][p] for p in d['names']]
    fit=Path(__file__).with_name('packet_class_returns.json')
    rows=spin(physical_rows(*json.loads(fit.read_bytes())['selected_rules']),1)
    sample,root=plant(data,1,rows,True)
    actual=[decode(root,p,1,rows) for p in sample]
    result=[]
    for length in (0,12,25,40,50,60,75,100,150):
        dom=[set(range(83)) for _ in range(83)]
        for panel,word in zip(sample[:8],actual[:8]):
            chart=list(range(83))
            for c,h in zip(panel[1:1+length],word):
                j=h//20
                dom[c].intersection_update(chart[20*j:20*(j+1)])
                chart=advance(chart,rows[j])
        # The true root is used only as a known valid matching. The allowed
        # edge sets returned are the union over ALL feasible matchings.
        assert all(root.index(x) in a for x,a in enumerate(dom))
        allowed=allowed_from_matching(dom,root)
        chart=list(range(83))
        guaranteed=[]
        for c,h in zip(sample[-1][1:],actual[-1]):
            slots=[chart.index(s) for s in allowed[c]]
            cs={s//20 for s in slots}
            if len(cs)!=1 or h//20 not in cs:
                break
            guaranteed.append(len(slots)==1)
            chart=advance(chart,rows[h//20])
        result.append(dict(width=length,training_classes=sum(min(length,len(p)-1) for p in sample[:8]),
                           pinned_labels=sum(len(v)==1 for v in allowed),
                           e5_unanimous_class_prefix=len(guaranteed),
                           e5_exact_heads_within_prefix=sum(guaranteed)))
    # Exhaustive small all-different check with surplus edges pruned.
    from itertools import permutations
    import random
    rng=random.Random(1839)
    for _ in range(24):
        owner=rng.sample(range(6),6)
        dom=[{s for s in range(6) if owner[s]==x or rng.randrange(3)==0} for x in range(6)]
        keys=[q for q in permutations(range(6)) if all(q[x] in dom[x] for x in range(6))]
        assert allowed_from_matching(dom,owner)==[{q[x] for q in keys} for x in range(6)]
    return dict(corpus_sha256=sha256(raw).hexdigest(),code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                rows_sha256=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                plant_root_sha256=sha256(bytes(root)).hexdigest(),results=result)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
