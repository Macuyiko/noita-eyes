import json

from repair import replay
from run import CORPUS, HERE, POLICY, REFIT, graph, instance, read, sha


def repair(g,k,original):
    colors = original.copy()
    pins = g["pins"]
    adj = [g["flattened"][a:b] for a,b in zip(g["offsets"],g["offsets"][1:])]
    history = []
    while clashes := [(a,b) for a,b in g["edges"] if colors[a]==colors[b]]:
        choice = None
        checked = set()
        for a,b in clashes:
            for vertex,other in ((a,b),(b,a)):
                old = colors[vertex]
                for new in range(k):
                    if old==new or (vertex,new) in checked:
                        continue
                    members = {vertex}
                    stack = [vertex]
                    while stack:
                        u = stack.pop()
                        target = new if colors[u]==old else old
                        for v in adj[u]:
                            if v not in members and colors[v]==target:
                                members.add(v)
                                stack.append(v)
                    if other in members:
                        continue
                    if any(pins[u]>=0 for u in members):
                        checked.update((u,new if colors[u]==old else old) for u in members)
                        continue
                    choice = (vertex,other,old,new,sorted(members))
                    break
                if choice:
                    break
            if choice:
                break
        if not choice:
            break
        vertex,other,old,new,members = choice
        for u in members:
            colors[u] = new if colors[u]==old else old
        remaining = sum(colors[a]==colors[b] for a,b in g["edges"])
        assert remaining < len(clashes)
        history.append(dict(vertex=vertex,other=other,color=new,flipped=members,before=len(clashes),
                            after=remaining))
    return dict(score=len(clashes),colors=colors,exchanges=history)


def physical(g,record,k,rows,ties):
    if record["score"]==0:
        maps = [[None]*83 for _ in range(k)]
        for a,b,v in g["edge_id"]:
            maps[record["colors"][v]][a] = b
        record.update(maps=maps,replay=replay(maps,rows,ties))


def main():
    history = HERE/"result.json"
    base = read(history)["cases"]
    corpus = read(CORPUS)["full"]
    ties = read(POLICY)["retained"]
    refits = {x["k"]:x["table"] for x in read(REFIT)["cases"] if x["name"].startswith("eyes")}
    results = []
    for control in base:
        k = control["k"]
        source = control["control"]
        support = [{m[a] for m in source["maps"]} for a in range(83)]
        g = graph(source["rows"],ties,support)
        near = control["known_colors"].copy()
        i = next(i for i,v in enumerate(g["pins"]) if v<0)
        near[i] = (near[i]+1)%k
        positive = repair(g,k,near)
        physical(g,positive,k,source["rows"],ties)
        results.append(dict(k=k,near=positive,blind=[]))
        for r in control["runs"]:
            answer = repair(g,k,r["colors"])
            physical(g,answer,k,source["rows"],ties)
            results[-1]["blind"].append(dict(seed=r["seed"],**answer))
        values = [r["score"] for r in results[-1]["blind"]]
        print(k,"near",positive["score"],"blind",values,flush=True)
        if min(values)==0:
            g = graph(corpus,ties,list(map(set,refits[k])))
            attempt = instance(g,k)
            results[-1]["actual"] = dict(direct=attempt,exchanged=[])
            for r in attempt["runs"]:
                answer = repair(g,k,r["colors"])
                physical(g,answer,k,corpus,ties)
                results[-1]["actual"]["exchanged"].append(dict(seed=r["seed"],**answer))
            print(k,"eyes",min(r["score"] for r in results[-1]["actual"]["exchanged"]),flush=True)
    files = (history,HERE/"EXCHANGE_PLAN.md",HERE/"exchange.py")
    (HERE/"exchange.json").write_text(json.dumps(dict(cases=results,hashes={p.name:sha(p) for p in files}),
                                                 separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
