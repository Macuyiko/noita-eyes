"""Exact output-inventory cliques for state/alphabet tradeoffs."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from run import HERE,ROOT,P,ties,plant


def maxclique(sets,h):
    n=len(sets)
    adj=[sum(1<<j for j,b in enumerate(sets) if i!=j and len(a|b)>h)
         for i,a in enumerate(sets)]
    best=[]
    def color(pool):
        order=[]
        colors=[]
        index=0
        while pool:
            index+=1
            eligible=pool
            while eligible:
                bit=eligible&-eligible
                v=bit.bit_length()-1
                eligible&=~(bit|adj[v])
                pool^=bit
                order.append(v)
                colors.append(index)
        return order,colors

    def visit(pool,chosen):
        nonlocal best
        if len(chosen)>len(best):
            best=chosen
        order,upper=color(pool)
        for v,bound in zip(reversed(order),reversed(upper),strict=True):
            if len(chosen)+bound<=len(best):
                return
            visit(pool&adj[v],chosen+[v])
            pool^=1<<v

    visit((1<<n)-1,[])
    return [sorted(sets[i]) for i in best]


def bound(rows,groups,h):
    sets={frozenset(rows[n][i] for n,i in g) for g in groups}
    inventory=set(x for a in rows.values() for x in a)
    sets.update(frozenset([x]) for x in inventory)
    if any(len(s)>h for s in sets):
        return dict(impossible=True)
    # A contained set adds no stronger pairwise conflict.
    sets=sorted((a for a in sets if not any(a<b for b in sets)),key=lambda x:tuple(sorted(x)))
    clique=maxclique(sets,h)
    full=[a for a in sets if len(a)==h]
    missing=inventory-set().union(*full)
    coverage=len(full)+(len(missing)+h-1)//h
    return dict(clique=clique,coverage_bound=coverage,
                bound=max(len(clique),coverage),full_sets=len(full),uncovered=len(missing))


def main():
    source=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(rel.read_bytes())["maximal"]
    output={}
    for gap,trim in product((11,12),(False,True)):
        groups=ties(windows,gap,trim)
        ctrl,_=plant(rows,groups,0)
        assert bound(ctrl,groups,5)["bound"]<=P
        result={h:bound(rows,groups,h) for h in range(4,13)}
        key=f"{gap}_{int(trim)}"
        output[key]=result
        print(key,[(h,r.get("bound")) for h,r in result.items()],flush=True)
    paths=(source,rel,HERE/"ALPHABET_PLAN.md",HERE/"run.py",Path(__file__))
    data=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"alphabet_result.json").write_text(json.dumps(data,indent=2)+"\n")


if __name__=="__main__":
    main()
