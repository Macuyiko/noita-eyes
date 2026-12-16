import json
import random

from run import CORPUS,HERE,K,direct,head,pattern,read,sha,shape_windows,tail


def tree(side):
    return [head(1) if side=="head" else tail(1)]+[0]*(K-1)


def witness(shape,parent,backward=False,limit=1000000):
    deck = list(range(83))
    oracle = {}
    word = []
    checks = 0
    truncated = False
    read_head = tail if backward else head

    def dfs(i,generic):
        nonlocal checks,truncated
        if i==len(shape):
            return True
        candidates = range(2+generic+1)
        target = shape[i]
        for u in candidates:
            if checks>=limit:
                truncated = True
                return False
            checks += 1
            out = deck[read_head(u)]
            if target in oracle and oracle[target]!=out or target not in oracle and out in oracle.values():
                continue
            old = deck.copy()
            a,b,c = tail(u),head(u),parent[u]
            if backward:
                deck[a],deck[b],deck[c] = deck[c],deck[a],deck[b]
            else:
                deck[a],deck[b],deck[c] = deck[b],deck[c],deck[a]
            fresh = target not in oracle
            oracle[target] = out
            word.append(u)
            if dfs(i+1,generic+(u==2+generic)):
                return True
            word.pop()
            if fresh:
                del oracle[target]
            deck[:] = old
        return False

    fit = dfs(0,0)
    if fit:
        if not backward:
            assert pattern(direct(list(range(83)),word,parent))==shape
        return dict(status="SAT",word=word,checks=checks)
    return dict(status="UNKNOWN" if truncated else "EXHAUSTED",checks=checks)


def fresh(raw,side):
    rng = random.Random(974100+(side=="tail"))
    chart = tree(side)
    rows,keys,inputs = {},{},{}
    for panel,row in raw.items():
        deck = list(range(83))
        rng.shuffle(deck)
        word = [rng.randrange(K) for _ in row[3:]]
        keys[panel],inputs[panel] = deck,word
        rows[panel] = row[:3]+direct(deck,word,chart)
    return dict(side=side,rows=rows,decks=keys,inputs=inputs)


def prehistory(raw):
    a,b = (raw[p] for p in ("E1","W1"))
    divergence = next(i for i in range(3,33) if a[i]!=b[i])
    mapping = dict(zip(a[33:50],b[33:50],strict=True))
    forced = sorted({x for x,y in mapping.items() if x!=y} | {y for x,y in mapping.items() if x!=y})
    assert divergence==25 and len(forced)==7
    return dict(prefix=(3,divergence),stutter=(33,50),moves=forced,
                bound_differences=(len(forced)+5)//6)


def main():
    raw = read(CORPUS)["full"]
    profiles = []
    for source in [fresh(raw,side) for side in ("head","tail")]+[None]:
        names = (source["side"],) if source else ("head","tail")
        sets = shape_windows(source["rows"] if source else raw)
        cases = []
        for side in names:
            result = []
            for shape in sorted(sets,key=lambda s:(len(s),s)):
                answer = witness(shape,tree(side))
                if source:
                    assert answer["status"]=="SAT"
                if answer["status"]=="EXHAUSTED":
                    back = witness(pattern(tuple(reversed(shape))),tree(side),backward=True)
                    assert back["status"]!="SAT"
                    answer["backward"] = back
                result.append(dict(shape=shape,site=sets[shape][0],count=len(sets[shape]),**answer))
            summary = {key:sum(r["status"]==key for r in result) for key in ("SAT","UNKNOWN","EXHAUSTED")}
            print(source is not None,side,summary,[(x["shape"],x["site"]) for x in result
                   if x["status"]=="EXHAUSTED"][:8],flush=True)
            cases.append(dict(side=side,results=result))
        profiles.append(dict(source=source,cases=cases))
    paths = (CORPUS,HERE/"result.json",HERE/"ONE_EDGE_PLAN.md",HERE/"near_star.py")
    (HERE/"near_star.json").write_text(json.dumps(dict(cases=profiles,prehistory=prehistory(raw),
        hashes={p.name:sha(p) for p in paths}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
