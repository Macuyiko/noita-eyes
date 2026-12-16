"""Exhaust the marked-card projection of fixed-anchor swap-and-rotate."""

import hashlib
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from itertools import combinations
from pathlib import Path
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def rotate(mask,by,n,full):
    return ((mask<<by)&full) | (mask>>(n-by))


def previous(required,anchors,single,s,n,full,read):
    before_rotation = (required>>s) | ((required<<(n-s))&full)
    via_head = before_rotation & read
    via_swap = (anchors if via_head & (via_head-1) else anchors & ~via_head) if via_head else 0
    return (before_rotation & ~anchors if single else before_rotation) | via_swap


def matching(regions,n):
    order = sorted(range(len(regions)),key=lambda i:regions[i].bit_count())
    owners = [-1]*n
    claimed = 0
    for label in order:
        reached = 0

        def add(c):
            nonlocal reached,claimed
            pool = regions[c]
            loose = pool & ~claimed
            if loose:
                bit = loose & -loose
                owners[bit.bit_length()-1] = c
                claimed |= bit
                return True
            while pool & ~reached:
                options = pool & ~reached
                bit = options & -options
                reached |= bit
                p = bit.bit_length()-1
                if add(owners[p]):
                    owners[p] = c
                    return True
            return False

        if not add(label):
            return None
    return owners


def profile(rows,n):
    first = [set() for _ in range(n)]
    required = set()
    for row in rows:
        last = {}
        for t,c in enumerate(row):
            if c in last:
                required.add(t-last[c])
            else:
                first[c].add(t)
            last[c] = t
    ordered = [tuple(sorted(v)) for v in first]
    return sorted(required),ordered,max((max(v,default=0) for v in ordered),default=0)


def try_case(profiles,s,anchors,n,k):
    full = (1<<n)-1
    read = (1<<k)-1
    mask = sum(1<<a for a in anchors)
    single = len(anchors)==1
    landing = rotate(mask,s,n,full)
    assert not landing & read
    frames = [read]

    def grow(length):
        while len(frames)<=length and frames[-1]!=full:
            frames.append(previous(frames[-1],mask,single,s,n,full,read))

    output = []
    for gaps,first,end in profiles:
        reason = None
        for distance in gaps:
            grow(distance-1)
            if landing & frames[min(distance-1,len(frames)-1)]==0:
                reason = f"gap{distance}"
                break
        if reason:
            output.append((reason,None))
            continue
        grow(end)
        domains = []
        for starts in first:
            allowed = full
            for j in starts:
                allowed &= frames[min(j,len(frames)-1)]
            if not allowed:
                reason = "empty_root"
                break
            domains.append(allowed)
        if reason:
            output.append((reason,None))
            continue
        q = matching(domains,n)
        output.append(("retained",q) if q is not None else ("root_matching",None))
    return output


def job(n,k,s,profiles,deadline):
    outside = [a for a in range(n) if (a+s)%n>=k]
    results = {}
    visited = 0
    closed = True
    for size in (1,2,3):
        if size>len(outside):
            continue
        status = [Counter(),Counter()]
        kept = [bytearray(),bytearray()]
        sample = [None,None]
        consumed = 0
        for index,anchors in enumerate(combinations(outside,size)):
            if index%128==0 and monotonic()>=deadline:
                closed = False
                break
            visits = try_case(profiles,s,anchors,n,k)
            if index%8==0:
                for out in kept:
                    out.append(0)
            for frame,(why,root) in enumerate(visits):
                status[frame][why] += 1
                if root is not None:
                    kept[frame][-1] |= 1<<(index%8)
                    if sample[frame] is None:
                        sample[frame] = dict(anchors=anchors,root=root)
            consumed += 1
        results[size] = dict(count=consumed,counts=status,bitmaps=[x.hex() for x in kept],examples=sample)
        visited += consumed
        if not closed:
            break
    return dict(width=k,stride=s,closed=closed,parameters=visited,by_size=results)


def main():
    doc = json.loads(CORPUS.read_bytes())
    rows = [doc["full"][name] for name in doc["names"]]
    assert sum(map(len,rows))==1036
    views = [profile(rows,83),profile([r[1:] for r in rows],83)]
    results = {}
    for k in (27,37):
        start = monotonic()
        limit = start+180
        with ProcessPoolExecutor(max_workers=6) as pool:
            futures = [pool.submit(job,83,k,s,views,limit) for s in range(83)]
            grid = {}
            for done in as_completed(futures):
                ans = done.result()
                grid[ans["stride"]] = ans
        totals = [Counter(),Counter()]
        for ans in grid.values():
            for group in ans["by_size"].values():
                for f,c in enumerate(group["counts"]):
                    totals[f].update(c)
        results[k] = dict(strides=grid,seconds=monotonic()-start,totals=totals)
        print(k,round(results[k]["seconds"],2),sum(r["closed"] for r in grid.values()),totals,flush=True)
    paths = (CORPUS,Path(__file__),HERE/"PLAN.md")
    payload = dict(scopes=["included","external"],results=results,
                   hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
