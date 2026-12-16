import json

from run import CORPUS,HERE,catalogue,cp_model,deck_word,digest,plant,read,repeats,sha,solver


def next_reads(body):
    found = {}
    targets = [len(body)]*len(body)
    for i,a in reversed(list(enumerate(body))):
        targets[i] = found.get(a,len(body))
        found[a] = i
    return targets


def build(body,cap=None,known=None):
    model = cp_model.CpModel()
    n = len(body)
    types = [[model.new_bool_var(f"pool_{i}_{kind}") for kind in range(4)] for i in range(n)]
    times = [[model.new_int_var(i,n,f"first_{i}_{s}") for s in range(3)]
             for i in range(n)]+[[n]*3]
    incoming = [[] for _ in body]
    terminals = [[],[],[]]
    outgoing = []
    for i,(row,jump) in enumerate(zip(types,next_reads(body),strict=True)):
        model.add_exactly_one(row)
        model.add(times[i][1]==i).only_enforce_if(row[0])
        model.add(times[i][0]==times[i+1][1]).only_enforce_if(row[0])
        model.add(times[i][2]==times[i+1][0]).only_enforce_if(row[0])
        model.add(times[i+1][2]==jump).only_enforce_if(row[0])
        pairs = {}
        for kind in range(1,4):
            slot = kind-1
            member = row[kind]
            for unrelated in range(3):
                if unrelated!=slot:
                    model.add(times[i][unrelated]==times[i+1][unrelated]).only_enforce_if(member)
            out = []
            last = n-1 if jump==n else jump-(1 if slot==1 else 2)
            for j in range(i+1,last+1):
                lit = model.new_bool_var(f"arc_{i}_{j}_{kind}")
                pairs[j,kind] = lit
                out.append(lit)
                incoming[j].append(lit)
                model.add_implication(lit,types[j][kind])
                model.add(times[i][slot]==j).only_enforce_if(lit)
                model.add(times[j+1][slot]==jump).only_enforce_if(lit)
            if jump==n:
                lit = model.new_bool_var(f"end_{i}_{kind}")
                pairs[n,kind] = lit
                terminals[slot].append(lit)
                out.append(lit)
                model.add(times[i][slot]==n).only_enforce_if(lit)
            model.add(sum(out)==member)
        outgoing.append(pairs)
    for row in incoming:
        model.add_at_most_one(row)
    model.add(sum(x for xs in terminals for x in xs)<=40)
    if cap is not None:
        model.add(sum(terminals[0])<=40-cap)
        model.add(sum(terminals[1]+terminals[2])<=cap)
    two = set(repeats(body))
    for i in range(n-2):
        h = outgoing[i].get((i+1,2))
        t = outgoing[i+1].get((i+2,3))
        terms = [(x,y) for x,y in ((h,types[i+2][0]),(t,types[i][0])) if x is not None]
        if i in two:
            opts = []
            for j,(x,y) in enumerate(terms):
                both = model.new_bool_var(f"return_{i}_{j}")
                model.add_implication(both,x)
                model.add_implication(both,y)
                opts.append(both)
            model.add_bool_or(opts)
        else:
            for a,b in terms:
                model.add_bool_or([~a,~b])
    if known:
        word,third,parent = known
        for i,(u,j) in enumerate(zip(word,next_reads(word),strict=True)):
            k = 0 if u==parent else 1 if u>=len(third) else (
                1 if third[u]==0 else 2 if third[u]%2 else 3)
            model.add(types[i][k]==1)
            if k:
                model.add(outgoing[i][j,k]==1)
    return model,types,outgoing


def actualize(body,types,arcs,sat,cap):
    n = len(body)
    word = [None]*n
    next_link = {}
    pools = {}
    for i,row in enumerate(types):
        kind, = (k for k,lit in enumerate(row) if sat.value(lit))
        if kind==0:
            word[i] = 0
            continue
        j, = (j for (j,k),lit in arcs[i].items() if k==kind and sat.value(lit))
        next_link[i] = j
        pools[i] = kind-1
    third = [0]
    generic = set(next_link)-set(next_link.values())
    for root in sorted(generic):
        here = root
        while here<n:
            assert word[here] is None and pools[here]==pools[root]
            word[here] = len(third)
            here = next_link[here]
        third.append(pools[root])
    assert all(a is not None for a in word)
    if cap is not None:
        third.extend([1]*(cap-sum(z!=0 for z in third)))
    third.extend([0]*(41-len(third)))
    assert len(third)==41
    predicted = deck_word(range(83),word,third)
    align,inverse = {},{}
    for a,b in zip(predicted,body,strict=True):
        assert align.setdefault(a,b)==b and inverse.setdefault(b,a)==a
    align.update(zip(sorted(set(range(83))-align.keys()),sorted(set(range(83))-inverse.keys()),strict=True))
    deck = [align[i] for i in range(83)]
    assert deck_word(deck,word,third)==body
    return dict(deck=deck,third=third,word=word,observed_nonroot=sum(third[u]!=0 for u in set(word)),
                key_sha256=digest(deck+third),input_sha256=digest(word))


def test(name,body,cap=None,known=None):
    model,types,arcs = build(body,cap,known)
    result,sat = solver(model,name,10 if known else 40,1 if known else 8)
    if result["status"] in ("OPTIMAL","FEASIBLE"):
        result.update(actualize(body,types,arcs,sat,cap))
    print(name,result["status"],round(result["seconds"],2),result.get("observed_nonroot"),flush=True)
    return result


def main():
    body = read(CORPUS)["full"]["W3"][3:]
    name,third = list(catalogue())[2]
    assert name=="star_HTT"
    source = plant(len(body),third,repeats(body),977002)
    pinned = test("pool_pin",source["body"],3,(source["word"],third,3))
    assert "word" in pinned
    blind = test("pool_blind",source["body"],3)
    result = dict(source=source,third=third,pinned=pinned,blind=blind)
    if "word" in blind:
        result["unrestricted"] = test("pool_eyes",body)
        result["three"] = test("pool_eyes_three",body,3)
    refs = (CORPUS,HERE/"POOL_PLAN.md",HERE/"run.py",HERE/"pool.py")
    result["hashes"] = {p.name:sha(p) for p in refs}
    (HERE/"pool.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
