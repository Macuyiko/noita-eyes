import json

from near_star import fresh,tree
from run import CORPUS,HERE,direct,head,pattern,read,sha,tail


def anchor(side):
    return [0,0,1] if side=="head" else [1,0,0]


def returns(rows):
    return [(p,i) for p,r in rows.items() for i in range(3,len(r)-2) if r[i]==r[i+2]]


def search(shape,side,reverse=False,limit=500000):
    known = anchor(side)
    if reverse:
        shape = pattern(shape[::-1])
        known.reverse()
    support = tree(side)
    deck = list(range(83))
    lookup = deck.copy()
    names = [-1]*(len(shape)+1)
    used = set()
    operations = []
    nodes = 0
    cap = False
    chosen_read = tail if reverse else head

    def dfs(at,generic):
        nonlocal nodes,cap
        if at==len(shape):
            return True
        cell = shape[at]
        prev = names[cell]
        if 7<=at<=9:
            candidates = [known[at-7]]
        elif prev>=0:
            slot = lookup[prev]
            u = (slot-1)//2
            if u<0 or slot!=chosen_read(u) or u>=2+generic:
                return False
            candidates = [u]
        else:
            candidates = range(3+generic)
        for u in candidates:
            if nodes>=limit:
                cap = True
                return False
            nodes += 1
            observed = deck[chosen_read(u)]
            if prev<0 and observed in used or prev>=0 and observed!=prev:
                continue
            if prev<0:
                names[cell] = observed
                used.add(observed)
            a,b,c = tail(u),head(u),support[u]
            old = deck[a],deck[b],deck[c]
            deck[a],deck[b],deck[c] = (old[2],old[0],old[1]) if reverse else (old[1],old[2],old[0])
            for p in (a,b,c):
                lookup[deck[p]] = p
            operations.append(u)
            if dfs(at+1,generic+(u==2+generic)):
                return True
            operations.pop()
            deck[a],deck[b],deck[c] = old
            for p in (a,b,c):
                lookup[deck[p]] = p
            if prev<0:
                names[cell] = -1
                used.remove(observed)
        return False

    if dfs(0,0):
        word = operations[::-1] if reverse else operations
        assert word[7:10]==anchor(side)
        produced = pattern(direct(list(range(83)),word,support))
        assert produced== (pattern(shape[::-1]) if reverse else shape)
        return dict(status="SAT",nodes=nodes,word=word)
    return dict(status="UNKNOWN" if cap else "EXHAUSTED",nodes=nodes)


def planted(raw,side):
    source = fresh(raw,side)
    located = []
    for j,p in enumerate(list(raw)[:5]):
        i = 20+j
        word = source["inputs"][p]
        word[i-3:i] = anchor(side)
        source["rows"][p] = raw[p][:3]+direct(source["decks"][p],word,tree(side))
        located.append((p,i))
    assert set(located).issubset(returns(source["rows"]))
    return source,located


def main():
    raw = read(CORPUS)["full"]
    testing = []
    for side in ("head","tail"):
        source,plants = planted(raw,side)
        testing.append((source,source["rows"],plants,side))
    for side in ("head","tail"):
        testing.append((None,raw,returns(raw),side))
    cases = []
    for source,rows,sites,side in testing:
        audience = []
        for panel,i in sites:
            shape = pattern(rows[panel][i-7:i+10])
            assert len(shape)==17 and shape[7]==shape[9]
            tests = [search(shape,side)]
            if tests[0]["status"]!="SAT":
                tests.append(search(shape,side,True))
            audience.append(dict(site=(panel,i-7,i+10),shape=shape,attempts=tests))
        if source:
            assert all(any(t["status"]=="SAT" for t in c["attempts"]) for c in audience)
        print(source is not None,side,[[(t["status"],t["nodes"]) for t in c["attempts"]] for c in audience],
              flush=True)
        cases.append(dict(source=source,side=side,checks=audience))
    files = (CORPUS,HERE/"near_star.json",HERE/"RETURN_PLAN.md",HERE/"return_words.py")
    (HERE/"return_words.json").write_text(json.dumps(dict(cases=cases,hashes={p.name:sha(p) for p in files}),
                                         separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
