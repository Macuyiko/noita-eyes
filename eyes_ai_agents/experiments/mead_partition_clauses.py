"""Learn reusable necessary class constraints from counterexamples to binary groupings."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from allomorph_transcribing import passes

here = Path(__file__).resolve().parent
src = here / "mead_class_screen.md"
corpus = here.parent / "data/corpus.json"
text = src.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
row = json.loads(corpus.read_bytes())["full"]["E4"][1:119]
letters = sorted(set(text))
size = len(letters)


def partition(i):
    return [int(hashlib.sha256(f"eyes-class-{i}{c}".encode()).digest()[0] < 128) for c in letters]


def labels(edges):
    groups = list(range(size))
    for a,b in edges:
        x,y = groups[a],groups[b]
        groups = [x if g == y else g for g in groups]
    return groups


def blocked(colors, clause):
    return all(colors[a] == colors[b] for a,b in clause)


def learn(txt, ct, true=None):
    pt = np.array([letters.index(c) for c in txt])
    ct = np.array(ct)
    def ok(colors):
        return bool(passes(pt,ct,np.array(colors)[pt],83))
    clauses = []
    for i in range(128):
        colors = partition(i)
        if any(blocked(colors,c) for c in clauses) or ok(colors):
            continue
        # A spanning star within each color encodes the complete trial partition.
        edges = []
        for color in set(colors):
            members = [j for j,v in enumerate(colors) if v == color]
            edges.extend((members[0],j) for j in members[1:])
        for e in edges.copy():
            smaller = [x for x in edges if x != e]
            if not ok(labels(smaller)):
                edges = smaller
        assert not ok(labels(edges))
        assert all(ok(labels([x for x in edges if x!=e])) for e in edges)
        clauses.append(edges)
    # When a card returns across both histories, a shared transport preserves
    # equality of start heads in both directions. Equal endpoint heads and
    # unequal start heads (or vice versa) therefore forbid equal histories.
    returns = {}
    for i,j in itertools.combinations(range(len(ct)),2):
        if ct[i] == ct[j]:
            returns.setdefault(j-i,[]).append((i,j))
    direct = {}
    for spans in returns.values():
        for (i,j),(k,l) in itertools.combinations(spans,2):
            if (pt[i] == pt[k]) == (pt[j] == pt[l]):
                continue
            edges = tuple(sorted({tuple(sorted((int(a),int(b)))) for a,b
                                  in zip(pt[i:j],pt[k:l]) if a!=b}))
            assert not ok(labels(edges))
            direct.setdefault(edges,[i,j,k,l])
    original = clauses.copy()
    clauses += list(direct)
    if true is not None:
        assert ok(true) and not any(blocked(true,c) for c in clauses)
    stats = dict(full_reject=0,rule_reject=0, learned_only=0, direct_only=0, evaluated=256)
    for i in range(1000,1256):
        colors = partition(i)
        rejected = not ok(colors)
        predicted = any(blocked(colors,c) for c in clauses)
        assert not predicted or rejected
        stats["full_reject"] += rejected
        stats["rule_reject"] += predicted
        stats["learned_only"] += any(blocked(colors,c) for c in original)
        stats["direct_only"] += any(blocked(colors,c) for c in direct)
    return dict(direct=[dict(pairs=[[letters[a],letters[b]] for a,b in es], endpoints=pos) for es,pos in direct.items()],clauses=[[[letters[a],letters[b]] for a,b in es] for es in clauses],**stats)


def planted():
    deck = list(range(83))
    colors = partition(129)
    ct = []
    for char in text:
        pos = letters.index(char)
        ct.append(deck[pos])
        step = 2 if colors[pos] else 5
        deck = deck[step:]+deck[:step]
        if not colors[pos]:
            deck[2],deck[20] = deck[20],deck[2]
    return ct,colors


ct,colors = planted()
result = {"target":learn(text,row),"rotated":learn(text[17:]+text[:17],row),"plant":learn(text,ct,colors)}
for name,r in result.items():
    print(name,len(r["clauses"]),r["rule_reject"],r["full_reject"], min(map(len,r["clauses"]),default=None))
result["scope"]="E4 raw [1,119), exact exposed N1469 crib, private-entry fixed distinct heads; split holds out partitions only. Plant identity deck, sorted heads, hash partition 129, rotations 2 or 5 plus slot swap as in script."
result["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,corpus,Path(__file__),here/"allomorph_transcribing.py")}
Path(__file__).with_suffix(".json").write_text(json.dumps(result))
