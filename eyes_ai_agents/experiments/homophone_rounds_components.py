import json
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from homophone_rounds import CORPUS,ties,partitions,verify

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    rows=[v[1:] for v in data.values()]
    edges=Counter(tuple(sorted((data[k][t],data[j][u]))) for es in ties(data).values() for (k,t),(j,u) in es)
    unseen=set(x for pair in edges for x in pair);components=[]
    while unseen:
        group=[min(unseen)]
        for x in group:
            for a,b in edges:
                if x in (a,b):
                    y=b if x==a else a
                    if y not in group:group.append(y)
        unseen-=set(group);components.append(sorted(group))
    report={}
    for kind in ('cycle','bag'):
        chosen=[]
        for comp in components:
            options=[(sum(1<<x for x in g),sum(edges[p] for p in combinations(g,2)),g) for g in partitions(rows,comp,kind)]
            @lru_cache(None)
            def dp(mask):
                if not mask:return 0,[]
                x=mask&-mask
                scores=[]
                for b,w,g in options:
                    if b&x and mask&b==b:
                        score,part=dp(mask^b)
                        scores.append((score+w,[g]+part))
                return max(scores)
            chosen.extend(dp(sum(1<<x for x in comp))[1])
        used={x for g in chosen for x in g}
        chosen.extend((x,) for x in range(83) if x not in used)
        verify(chosen,rows,kind)
        score=sum(edges[p] for g in chosen for p in combinations(g,2))
        print(kind,score,flush=True)
        report[kind]=dict(retained=score,groups=chosen)
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(results=report,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('homophone_rounds.py'))}),indent=1))

if __name__=='__main__':main()
