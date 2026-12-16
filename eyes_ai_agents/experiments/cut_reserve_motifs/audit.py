from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
rows = json.loads((ROOT/"data/corpus.json").read_bytes())["full"]
data = json.loads((HERE/"long_result.json").read_bytes())
for path,digest in data["hashes"].items():
    assert sha256((ROOT/path).read_bytes()).hexdigest()==digest


def impossible(row,k,shift):
    def assign(options, used, classes):
        if not options:
            return True
        for slot, needs in options[0]:
            if slot not in used and all(classes.get(h,b)==b for h,b in needs.items()):
                if assign(options[1:],used|{slot},classes|needs):
                    return True
        return False

    def visit(deck, t, allowed, history):
        card = row[t]
        available = set(deck[:k])
        if card in allowed:
            available.intersection_update(allowed[card])
        if not available:
            return True
        updated = allowed | {card:available}
        if t==len(row)-1:
            options = []
            for eye,slots in updated.items():
                choices = []
                for slot in slots:
                    needs = {}
                    for j,(layout,bit) in enumerate(history):
                        if row[j]==eye:
                            head = layout.index(slot)
                            if needs.setdefault(head,bit)!=bit:
                                break
                    else:
                        choices.append((slot,needs))
                options.append(choices)
            return not assign(sorted(options,key=len),set(),{})
        cut = deck[-shift:]+deck[:-shift]
        flipped = cut[:k]+cut[k:][::-1]
        return (visit(cut,t+1,updated,history+[(deck,0)])
                and visit(flipped,t+1,updated,history+[(deck,1)]))

    return visit(list(range(83)),0,{},[])


audited = set()
misses = set()
replays = 0
for frame in data["results"].values():
    for params,(_,cases) in frame["outcomes"].items():
        k,shift = map(int,params.split(","))
        for (panel,start,stop),status,_,cert in cases:
            row = rows[panel][start:stop]
            if status=="UNSAT":
                key = (k,shift,panel,start,stop)
                if key not in audited:
                    audited.add(key)
                    if not impossible(row,k,shift):
                        misses.add(key)
                continue
            if status!="SAT":
                continue
            bits,allocation = cert
            labels = list(dict.fromkeys(row))
            deck = [None]*83
            for index,slot in allocation:
                assert deck[slot] is None
                deck[slot] = labels[index]
            classes = {}
            for eye,bit in zip(row,bits+[None]):
                head = deck.index(eye)
                assert head<k
                if bit is not None:
                    assert classes.setdefault(head,bit)==bit
                    deck = deck[-shift:]+deck[:-shift]
                    if bit:
                        deck[k:] = deck[k:][::-1]
            replays += 1
print(f"Verified {replays} physical motif witnesses and {len(audited)-len(misses)} "
      f"distinct exclusions by literal shared-word enumeration.")
assert not misses, sorted(misses)
