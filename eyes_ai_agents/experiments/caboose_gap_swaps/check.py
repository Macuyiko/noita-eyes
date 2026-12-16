import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here/"result.json").read_bytes())
for file,h in result["hashes"].items():
    assert hashlib.sha256((root/file).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
copies = [("E2",45),("E2",80),("W1",40),("W1",70)]
assert rows["W1"][51]!=rows["W1"][53]
count = 0
for r in result["results"]:
    k = r["boundary"]
    if r["status"]=="unsat":
        assert (k,r["mode"],r["legacy"])==(11,"same",True)
        continue
    assert r["status"]=="sat"
    moves = r["swaps"]
    assert all(a!=b for a,b in moves)
    assert set(x[0] for x in moves).isdisjoint(x[1] for x in moves)
    assert (moves[0]==moves[1])==(r["mode"]=="same")
    assert (moves[0][1]==moves[1][1])==(r["mode"]!="two")
    entry,exit = [],[]
    for (n,t),fixed in zip(copies,r["slots"],strict=True):
        deck = [None]*83
        for v,i in fixed.items():
            assert deck[i] is None
            deck[i] = int(v)
        unplaced = iter(sorted(set(range(83))-set(deck)))
        deck = [next(unplaced) if v is None else v for v in deck]
        assert sorted(deck)==list(range(83))
        entry.append(deck.copy())
        if n=="W1":
            for i,(a,b) in enumerate(moves):
                assert deck[a]==rows[n][t+k+i]
                deck[a],deck[b] = deck[b],deck[a]
        exit.append(deck)
    for col in range(24):
        offset = 2 if col>=k else 0
        decks = exit if col>=k else entry
        slots = {deck.index(rows[n][t+col+(offset if n=="W1" else 0)])
                 for (n,t),deck in zip(copies,decks,strict=True)}
        assert len(slots)==1
    if r["legacy"] and k==11:
        assert entry[0].index(rows["E2"][56])==moves[0][0]
    count += 1
assert count==11
print("PASS eleven physical bridge witnesses and direct early repeated-symbol obstruction")
