from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
for file in ("sixty_result.json","warm_result.json","completion_result.json","cyclic_result.json"):
    record = json.loads((here/file).read_bytes())
    for path,digest in record["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest

raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
wand = json.loads((root/"experiments/launch_wand_order/result.json").read_bytes())["members"]
rank = next(iter(wand.values()))[0]["ranks"]


def feasible(rows,deck,shift):
    prefixes = set(tuple(row[:i]) for row in rows for i in range(1,len(row)+1))
    ordered = sorted(prefixes,key=lambda p:(len(p),p))

    def visit(i,states,classes):
        if i==len(ordered):
            return True
        prefix = ordered[i]
        layout = states[prefix[:-1]]
        head = layout.index(prefix[-1])
        if head>=39:
            return False
        cut = layout.copy()
        for _ in range(shift):
            cut.insert(0,cut.pop())
        for bit in (classes[head],) if head in classes else (0,1):
            moved = cut if not bit else cut[:39]+cut[39:][::-1]
            if visit(i+1,states|{prefix:moved},classes|{head:bit}):
                return True
        return False

    return visit(0,{():deck},{})


actual = json.loads((here/"cyclic_result.json").read_bytes())["results"]
orders = dict(numeric=list(range(83)),ranks=rank,inverse=[rank.index(x) for x in range(83)])
for first in (0,1):
    for name,order in orders.items():
        depths = Counter()
        for cycle in (order,order[::-1]):
            for rotation in range(83):
                deck = cycle[rotation:]+cycle[:rotation]
                for shift in (39,40,41):
                    depth = 0
                    for width in range(1,6):
                        if not feasible([row[first:first+width] for row in raw.values()],deck,shift):
                            break
                        depth = width
                    assert depth<5
                    depths[depth] += 1
        assert depths=={int(k):v for k,v in actual[f"{first},{name}"]["depths"].items()}
print("PASS: result hashes and independent exact depths for all 2,988 cyclic cases")
