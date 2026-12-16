from collections import deque
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
old = root/"experiments/chaocipher_orbit_window/coverage.json"
source = root/"data/corpus.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
previous = json.loads(old.read_bytes())
n = 83


def rotate(row,r):
    return row[r:]+row[:r]


def step(left,right,read,slot):
    p = right.index(read)
    left = rotate(left,p)
    output = left[0]
    left.insert(41,left.pop(1))
    right = rotate(right,(p+1)%n)
    right.insert(slot,right.pop(2))
    return output,left,right


def maps(active,slot):
    transforms = {}
    for read in active:
        _,left,right = step(list(range(n)),list(range(n)),read,slot)
        # The updated right head is the former successor of read.
        # Shift the two arrays together to that frame's original origin.
        align = right.index(0)
        left,right = rotate(left,align),rotate(right,align)
        assert all(right[p]==p for p in active)
        transforms[read] = [left.index(x) for x in range(n)]
    return transforms


def read_path(token,active,transforms):
    queue = deque([(token,[])])
    seen = {token}
    while queue:
        p,path = queue.popleft()
        if p in active:
            return path+[p]
        for read,transport in transforms.items():
            target = transport[p]
            if target not in seen:
                seen.add(target)
                queue.append((target,path+[read]))


lookup = {(slot,tuple(case["active"])):case for slot,cases in previous["results"].items()
          for case in cases}
summary = {}
for (slot,active),item in lookup.items():
    transforms = maps(active,int(slot))
    paths = {token:read_path(token,active,transforms) for token in range(n)}
    missing = [t for t,path in paths.items() if path is None]
    for token in item["unseen"]:
        path = paths[token]
        if path is None:
            continue
        left,right = list(range(n)),list(range(n))
        for read in path:
            observed,left,right = step(left,right,read,int(slot))
        assert observed==token
    summary[f"{slot}:{','.join(map(str,active))}"] = dict(
        missing=missing,former_unread={t:paths[t] for t in item["unseen"]})
    if missing: print(slot,active,"missing",missing)
print("All 83 reachable:",sum(not x["missing"] for x in summary.values()),"of",len(summary))
paths = (source,old,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"result.json").write_text(json.dumps(dict(results=summary,hashes=hashes),indent=2)+"\n")
