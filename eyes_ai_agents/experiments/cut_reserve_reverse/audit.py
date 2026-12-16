from hashlib import sha256
import json
from pathlib import Path

from run import previous

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
for path, digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest() == digest

for k in range(1,42):
    for shift in range(k,84-k):
        deck = list(range(83))
        cut = deck[-shift:]+deck[:-shift]
        flipped = cut[:k]+cut[k:][::-1]
        for site,(a,b) in enumerate(zip(cut,flipped)):
            assert previous(1<<site,k,shift) == (1<<a)|(1<<b)

raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
for first,(counts,survivors) in saved["results"].items():
    gaps = set()
    for row in raw.values():
        last = {}
        for i,eye in enumerate(row[int(first):],int(first)):
            if eye in last:
                gaps.add(i-last[eye])
            last[eye] = i
    passing = set()
    for k in range(1,42):
        for shift in range(k,84-k):
            reachable = set(range(k))
            possible = set()
            for gap in range(1,max(gaps)+1):
                cut = {(p+shift)%83 for p in reachable}
                reachable = cut | {82+k-p for p in cut if p>=k}
                if min(reachable)<k:
                    possible.add(gap)
                elif gap in gaps:
                    break
            if gaps <= possible:
                passing.add((k,shift))
    assert len(passing) == counts.get("consecutive_repeat_gaps",0)
    assert set(map(tuple,survivors)) <= passing
    assert len(survivors) == counts.get("common_reset",0)
print("PASS: hashes, all literal inverse steps, both repeat-gap inventories")
