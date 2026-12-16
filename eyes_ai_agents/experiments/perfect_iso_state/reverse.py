import itertools
import json
from pathlib import Path

from no_double import screen
from state_loops import build, start_ties
from word_closure import HERE, REPEATS, SOURCE, digest, graph, scan


def close(rows, ties, shared):
    positive = []
    negatives = set()
    for step in range(10):
        r = screen(rows,ties,shared)
        for x in r["reverse"]["mismatches"]:
            negatives.add(tuple(sorted((x["source"],x["destination"]))))
        new = r["reverse"]["matches"]
        if not new:
            return dict(matches=positive, mismatches=sorted(negatives), rounds=step+1, failure=None)
        positive.extend(new)
        ties = ties + [(("reverse",step),(x["source"],x["destination"])) for x in new]
        tags,_ = graph(rows,ties)
        conflict = [p for p in negatives if tags[p[0]] == tags[p[1]]]
        r,_ = scan(rows,ties)
        if conflict or r["failures"]:
            return dict(matches=positive,mismatches=sorted(negatives),rounds=step+1,
                        failure=dict(inequalities=sorted(conflict),words=r["failures"]))
    return dict(matches=positive,mismatches=sorted(negatives),rounds=10,failure=None,capped=True)


def main():
    rows=json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior=HERE/"no_double.json"
    baseline=json.loads(prior.read_bytes())
    assert baseline["hashes"]["corpus.json"]==digest(SOURCE)
    cache={}
    cases=[]
    for trim,gap,cab,shared in itertools.product(range(2),list(itertools.product((11,12),repeat=2)),
                                                 ((),REPEATS,tuple(range(24))),(False,True)):
        ties=build(trim,15,gap,cab)
        if shared:
            ties+=start_ties(rows)
        key=tuple(ties),shared
        if key not in cache:
            cache[key]=close(rows,ties,shared)
        cases.append(dict(trim=trim,gaps=gap,caboose=len(cab),shared=shared,analysis=list(cache).index(key)))
        if gap==(11,11):
            r=cache[key]
            print(trim,len(cab),shared,len(r["matches"]),len(r["mismatches"]),r["rounds"],r["failure"])
    receipt=dict(hashes={p.name:digest(p) for p in
                         (SOURCE,prior,Path(__file__),HERE/"no_double.py",HERE/"REVERSE_PLAN.md")},
                 coordinates="zero-based header-inclusive input destinations",
                 cases=cases,analyses=list(cache.values()))
    (HERE/"reverse.json").write_text(json.dumps(receipt,separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
