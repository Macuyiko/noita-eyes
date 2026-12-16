import hashlib
import itertools
import json
import random
import time
from collections import defaultdict
from pathlib import Path

import z3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
K = 41


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def head(u):
    return 2*u+1


def tail(u):
    return 2*u+2


def move(u,z,a):
    if a==tail(u):
        return head(u)
    if a==head(u):
        return z
    if a==z:
        return tail(u)
    return a


def rule(u,v,w,child):
    return (w==v and child[v]==tail(u)) or (u==v and child[v]==head(w))


def pattern(row):
    first = {}
    return tuple(first.setdefault(a,len(first)) for a in row)


def direct(deck,word,third):
    out = []
    state = deck.copy()
    for u in word:
        a,b,c = tail(u),head(u),third[u]
        out.append(state[b])
        state[a],state[b],state[c] = state[b],state[c],state[a]
    return out


def plant(rows,index):
    rng = random.Random(974000+index)
    order = list(range(K))
    rng.shuffle(order)
    z = [None]*K
    for i,u in enumerate(order):
        root = rng.randrange(2*i+1) if index else 0
        z[u] = 0 if root==0 else 2*order[(root-1)//2]+1+(root-1)%2
    for u,v,w in itertools.product(range(K),repeat=3):
        actual = move(v,z[v],head(w))==tail(u)
        assert actual==rule(u,v,w,z)
        if actual:
            assert (u==v) != (v==w)
    generated,books,words = {},{},{}
    for panel,source in rows.items():
        deck = list(range(83))
        rng.shuffle(deck)
        word = [rng.randrange(K) for _ in source[3:]]
        original = direct(deck,word,z)
        generated[panel] = source[:3]+original
        books[panel] = deck
        words[panel] = word
    measured = sum(r[j]==r[j+2] for r in generated.values() for j in range(3,len(r)-2))
    expected = sum(rule(u,v,w,z) for row in words.values() for u,v,w in zip(row,row[1:],row[2:]))
    assert measured==expected
    return dict(rows=generated,third=z,decks=books,inputs=words,return_count=measured)


def shape_windows(rows):
    uses = defaultdict(list)
    for panel,row in rows.items():
        for length in range(3,11):
            for start in range(3,len(row)-length+1):
                uses[pattern(row[start:start+length])].append([panel,start,start+length])
    return uses


def local(shape,millis):
    n = len(shape)
    bits = (3*n).bit_length()

    def value(a):
        return z3.BitVecVal(a,bits)

    def bounded(a,b):
        return z3.ULE(a,value(b))

    u = [z3.BitVec(f"u{i}",bits) for i in range(n)]
    z = [z3.BitVec(f"z{i}",bits) for i in range(n)]
    depth = [z3.BitVec(f"d{i}",bits) for i in range(n)]
    solver = z3.Solver()
    solver.set(timeout=millis)
    solver.add(*(bounded(x,i) for i,x in enumerate(u)))
    for i,(third,d) in enumerate(zip(z,depth,strict=True)):
        solver.add(bounded(third,3*n),bounded(d,n),third!=value(head(i)),third!=value(tail(i)))
        for j in range(n):
            solver.add(z3.Implies(z3.Or(third==value(head(j)),third==value(tail(j))),
                                  z3.ULT(depth[j],d)))
    heads = [2*x+1 for x in u]
    tails = [x+1 for x in heads]
    third = []
    for j,x in enumerate(u):
        y = z[0]
        for i in range(1,j+1):
            y = z3.If(x==value(i),z[i],y)
        third.append(y)
    positions = []
    for j,arg in enumerate(heads):
        for i in reversed(range(j)):
            arg = z3.If(arg==heads[i],third[i],
                   z3.If(arg==tails[i],heads[i],
                    z3.If(arg==third[i],tails[i],arg)))
        positions.append(arg)
    for a,b in itertools.combinations(range(n),2):
        solver.add((positions[a]==positions[b]) if shape[a]==shape[b] else (positions[a]!=positions[b]))
    result = solver.check()
    if result!=z3.sat:
        return dict(status="UNKNOWN" if result==z3.unknown else "UNSAT_UNCERTIFIED")
    model = solver.model()
    word = [model.eval(x).as_long() for x in u]
    partial = [model.eval(x).as_long() for x in z]
    extension = [0]*K
    for a,b in enumerate(partial):
        extension[a] = b
    # Labels 2*n+1..3*n are heads or tails of inactive inputs.
    assert all(x in range(83) for x in extension)
    for i in range(K):
        path = {i}
        s = extension[i]
        while s!=0:
            j = (s-1)//2
            assert j not in path
            path.add(j)
            s = extension[j]
    replay = direct(list(range(83)),word,extension)
    assert pattern(replay)==shape
    return dict(status="SAT",word=word,third=partial,replay=replay)


def screen(rows):
    positions = shape_windows(rows)
    cases = []
    start = time.monotonic()
    for shape in sorted(positions,key=lambda s:(len(s),s)):
        budget = min(1.5,60-(time.monotonic()-start))
        result = local(shape,max(1,int(budget*1000))) if budget>0 else dict(status="UNRUN")
        cases.append(dict(shape=shape,count=len(positions[shape]),site=positions[shape][0],**result))
    return cases


def main():
    full = read(CORPUS)["full"]
    assert sum(map(len,full.values()))==1036
    stages = []
    for i in range(3):
        source = plant(full,i) if i<2 else None
        rows = source["rows"] if source else full
        output = screen(rows)
        stats = defaultdict(int)
        for r in output:
            stats[r["status"]] += 1
        print(i,dict(stats),[(r["site"],r["shape"]) for r in output if r["status"]=="UNSAT_UNCERTIFIED"][:6],
              flush=True)
        stages.append(dict(source=source,cases=output))
        (HERE/"result.json").write_text(json.dumps(dict(cases=stages,hashes={p.relative_to(ROOT).as_posix():sha(p)
            for p in (CORPUS,HERE/"PLAN.md",Path(__file__))}),separators=(",",":")),encoding="utf-8")
        if source:
            assert all(r["status"]=="SAT" for r in output)


if __name__=="__main__":
    main()
