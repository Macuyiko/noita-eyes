"""Independent physical trajectories, root matching and window verification."""

import json
import random
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import combinations,permutations
from math import comb
from pathlib import Path

from joint import two_cards
from run import CORPUS,HERE,ROOT,digest,previous,profile,try_case


def project_pairs(signature,n,k,s,anchors):
    states = {(x,y) for x in range(n) for y in range(n) if x!=y}
    for read in reversed(signature):
        before = set()
        for p,q in states:
            x,y = (p-s)%n,(q-s)%n
            if read==0 and x in anchors:
                before.update((h,x if y==h else y) for h in range(k))
            elif read==1 and y in anchors:
                before.update((y if x==h else x,h) for h in range(k))
            elif read==2:
                for anchor in anchors:
                    if anchor in (x,y):
                        continue
                    if k>int(x<k)+int(y<k):
                        before.add((x,y))
                    if x<k:
                        before.add((anchor,y))
                    if y<k:
                        before.add((x,anchor))
        states = before
        if not states:
            break
    return bool(states)


def paired_target(batch):
    counts = Counter()
    for k,s,a,signatures,outcomes in batch:
        for sig,possible in zip(signatures,outcomes,strict=True):
            assert project_pairs(sig,83,k,s,a)==possible
            counts["passed" if possible else "rejected"] += 1
    return counts


def scalar_steps(n,k,s,anchors):
    out = []
    for card in range(n):
        options = set()
        for h in range(k):
            if h==card:
                continue
            for pivot in anchors:
                options.add(((h if card==pivot else card)+s)%n)
        out.append(options)
    return out


def literal_marked(rows,n,k,s,anchors):
    regions = []
    successors = scalar_steps(n,k,s,anchors)
    arrive = {(a+s)%n for a in anchors}
    for c in range(n):
        possible = set(range(n))
        for row in rows:
            required = set(range(n))
            for value in reversed(row):
                required = (set(range(k)) if arrive & required else set()) if value==c else {
                    h for h,jump in enumerate(successors) if required & jump}
            possible &= required
        regions.append(possible)
    return regions


def direct_regions(rows,n,k,s,anchors):
    """Share literal transition powers across every first read and gap."""
    first = [[] for _ in range(n)]
    gaps = set()
    for row in rows:
        seen = defaultdict(list)
        for t,c in enumerate(row):
            seen[c].append(t)
        for c,times in seen.items():
            first[c].append(times[0])
            gaps.update(b-a for a,b in zip(times,times[1:]))
    operators = scalar_steps(n,k,s,anchors)
    powers = [set(range(k))]
    horizon = max([g-1 for g in gaps]+[max(a,default=0) for a in first])
    for _ in range(horizon):
        powers.append({q for q,legal in enumerate(operators) if legal & powers[-1]})
    if any(not (powers[d-1] & {(a+s)%n for a in anchors}) for d in gaps):
        return None
    return [set.intersection(set(range(n)),*(powers[t] for t in choices)) for choices in first]


def has_matching(regions):
    taken = {}
    for card in sorted(range(len(regions)),key=lambda c:len(regions[c])):
        control = {card:None}
        stack = [card]
        for c in stack:
            unused = regions[c]-taken.keys()
            if unused:
                slot = min(unused)
                while slot is not None:
                    taken[slot] = c
                    slot,c = control[c] or (None,None)
                break
            for slot in regions[c]:
                bump = taken[slot]
                if bump not in control:
                    control[bump] = slot,c
                    stack.append(bump)
        else:
            return False
    return True


def scalar_spot(rows,k,s,pivots):
    dom = direct_regions(rows,83,k,s,pivots)
    return dom is not None and has_matching(dom)


def miniature():
    rng = random.Random(118000)
    n = 5
    all_ = (1<<n)-1
    charts = tuple(permutations(range(n)))
    scalar_masks=pair_cases=0
    for k in (2,3):
        for shift in range(n):
            outside = [x for x in range(n) if (x+shift)%n>=k]
            for count in range(1,1+min(3,len(outside))):
                for anchor in combinations(outside,count):
                    pivot_mask = sum(1<<p for p in anchor)
                    reference = scalar_steps(n,k,shift,anchor)
                    for mask in range(1<<n):
                        before = previous(mask,pivot_mask,count==1,shift,n,all_,(1<<k)-1)
                        direct = sum(1<<p for p,r in enumerate(reference) if any(mask>>q&1 for q in r))
                        assert before==direct
                        scalar_masks += 1

                    @lru_cache(maxsize=None)
                    def playable(deck,signature):
                        if not signature:
                            return True
                        observed = signature[0]
                        for h in range(k):
                            token = min(deck[h],2)
                            if token!=observed:
                                continue
                            for a in anchor:
                                state = list(deck)
                                state[h],state[a] = state[a],state[h]
                                next_ = tuple(state[(p-shift)%n] for p in range(n))
                                if playable(next_,signature[1:]):
                                    return True
                        return False

                    for i in range(8):
                        sig = (0,*[rng.randrange(3) for _ in range(6)])
                        allowed = any(playable(q,sig) for q in charts)
                        assert allowed==two_cards(sig,anchor,n,k,shift)==project_pairs(sig,n,k,shift,anchor)
                        pair_cases += 1
                    draw = [[rng.randrange(n) for _ in range(5)] for _ in range(2)]
                    joined = direct_regions(draw,n,k,shift,anchor)
                    base = literal_marked(draw,n,k,shift,anchor)
                    assert (has_matching(joined) if joined is not None else False)==has_matching(base)
    return dict(scalar_masks=scalar_masks,paired_patterns=pair_cases)


def large_controls(lengths):
    output = []
    for i,(n,k,s) in enumerate(((83,27,39),(83,37,9),(83,27,2),(83,37,44))):
        rng = random.Random(118010+i)
        pivot = rng.sample([q for q in range(n) if (q+s)%n>=k],1+i%3)
        root = rng.sample(range(n),n)
        rows = []
        for length in lengths:
            q = root.copy()
            out = []
            for _ in range(length):
                h = rng.randrange(k)
                a = pivot[h%len(pivot)]
                out.append(q[h])
                q[h],q[a] = q[a],q[h]
                q = [q[(p-s)%n] for p in range(n)]
            rows.append(out)
        assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
        a,_ = try_case([profile(rows,n)],s,pivot,n,k)[0]
        assert a=="retained"
        check = direct_regions(rows,n,k,s,pivot)
        assert all(root.index(c) in reg for c,reg in enumerate(check))
        output.append(dict(k=k,s=s,anchors=pivot,root_sha256=digest_payload(root),ciphertext_sha256=digest_payload(rows)))
    return output


def digest_payload(value):
    import hashlib
    return hashlib.sha256(json.dumps(value,separators=(",",":")).encode()).hexdigest()


def arithmetic(views,theorem):
    counts = []
    for raw,record in zip(views,theorem,strict=True):
        gaps = set()
        for line in raw:
            where = defaultdict(list)
            for i,c in enumerate(line):
                where[c].append(i)
            for seq in where.values():
                gaps.update(b-a for a,b in zip(seq,seq[1:]) if b-a<=83)
        assert sorted(gaps)==record["lags"]
        fit = [(max((a+s*g)%83 for g in gaps)+1,s,a) for s in range(1,83) for a in range(83)]
        best = min(t[0] for t in fit)
        assert best==record["min_width"]
        assert {(s,a) for width,s,a in fit if width==best}==set(map(tuple,record["settings"]))
        counts.append(len(fit))
    return counts


def main():
    paths = {name:HERE/f"{name}.json" for name in ("result","joint")}
    stored = {k:json.loads(p.read_bytes()) for k,p in paths.items()}
    for body in stored.values():
        assert all(digest(ROOT/p)==h for p,h in body["hashes"].items())
    data = json.loads(CORPUS.read_bytes())
    rows = [data["full"][name] for name in data["names"]]
    assert sum(map(len,rows))==1036
    views = [rows,[r[1:] for r in rows]]
    arithmetic_checks = arithmetic(views,stored["joint"]["width_projection"])
    totals = {}
    paired_checks = []
    scalar_checks = 0
    for width,scope in stored["result"]["results"].items():
        k = int(width)
        total = Counter()
        join = stored["joint"]["joint"][width]
        for stride,group in scope["strides"].items():
            s = int(stride)
            assert group["closed"]
            outside = [a for a in range(83) if (a+s)%83>=k]
            join_lookup = {tuple(c["anchors"]):c for c in join.get(stride,[])}
            earlier = set()
            for size,values in group["by_size"].items():
                length = comb(83-k,int(size))
                assert length==values["count"]
                total["parameters"] += length
                for f,bitmap in enumerate(values["bitmaps"]):
                    octets = bytes.fromhex(bitmap)
                    stock = int.from_bytes(octets,"little")
                    first = values["counts"][f]
                    assert not stock>>length and stock.bit_count()==first.get("retained",0)
                    assert sum(first.values())==length
                    for rank,anchor in enumerate(combinations(outside,int(size))):
                        passed = bool(octets[rank//8]>>(rank%8)&1)
                        if rank in {0,length-1} or (int(size)==1 and s in (0,29,37)):
                            if int(size)==1 and s and k<stored["joint"]["width_projection"][f]["min_width"]:
                                assert not passed
                            else:
                                assert scalar_spot(views[f],k,s,anchor)==passed
                            scalar_checks += 1
                        if int(size)!=2 or not passed:
                            continue
                        earlier.add(anchor)
                        item = join_lookup[anchor]
                        assert item["frames"][f] and item["failure"] is not None
                        bound = item["failure"][f]
                        traces = stored["joint"]["patterns"][f]
                        if bound is not None:
                            paired_checks.append((k,s,anchor,[traces[bound]["trace"]],[False]))
                            total[f"paired_fail_{f}"] += 1
                        elif rank%71==0:
                            paired_checks.append((k,s,anchor,[r["trace"] for r in traces],[True]*len(traces)))
                if values["examples"][0]:
                    example = values["examples"][0]
                    legal = direct_regions(views[0],83,k,s,example["anchors"])
                    assert all(slot in legal[c] for slot,c in enumerate(example["root"]))
            assert earlier==set(join_lookup)
        totals[width] = total
    chunks = [paired_checks[i:i+32] for i in range(0,len(paired_checks),32)]
    pair_totals = Counter()
    with ProcessPoolExecutor(max_workers=6) as pool:
        for c in pool.map(paired_target,chunks):
            pair_totals.update(c)
    output = dict(status="PASS",code_sha256=digest(Path(__file__)),inputs={k:digest(v) for k,v in paths.items()},
                  totals=totals,scalar_spots=scalar_checks,one_anchor_arithmetic=arithmetic_checks,paired=pair_totals,
                  miniature=miniature(),controls=large_controls(list(map(len,rows))))
    (HERE/"audit.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    print(output,flush=True)


if __name__=="__main__":
    main()
