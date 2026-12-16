"""Scan compact R3 warm-ups with at most two uses of a nonaffine trigger."""

import hashlib
import json
import random
from pathlib import Path
from time import monotonic

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
P,K = 83,42
NAMES = ("SWAP01","REV27","REV37","REV_TAIL","FARO82","MONGEAN","INV83")


def trigger(family,s):
    identity = list(range(P))
    cut = identity[s:]+identity[:s]
    if family == "SWAP01":
        base = [1,0]+identity[2:]
        return [cut[j] for j in base]
    if family in ("REV27","REV37"):
        front = int(family[-2:])
        base = identity[:front][::-1]+identity[front:]
        return [cut[j] for j in base]
    if family == "REV_TAIL":
        base = identity[:41]+identity[41:][::-1]
    elif family == "FARO82":
        base = [0]+[x for pair in zip(range(1,42),range(42,83),strict=True) for x in pair]
    elif family == "MONGEAN":
        return list(range(82,-1,-2))+list(range(1,83,2))
    elif family == "INV83":
        base = [0]+[pow(i,-1,P) for i in range(1,P)]
    else:
        raise ValueError(family)
    return [base[j] for j in cut]


@njit(inline="always")
def warm_position(c,count,a,b,last,inverse):
    if count == 0:
        return (c+P-last)%P
    first = inverse[(c+P-a)%P]
    if count == 1:
        return (first+P-last)%P
    second = inverse[(first+P-b)%P]
    return (second+P-last)%P


@njit(inline="always")
def prefix(row,count,a,b,last,s,inverse,trace):
    triggers = 0
    shift = 0
    for i,c in enumerate(row):
        pos = warm_position(c,count,a,b,last,inverse)
        for r in range(triggers):
            pos = inverse[(pos+P-trace[r])%P]
        h = (pos+P-shift)%P
        if h >= K:
            return i
        if h:
            shift = (shift+s)%P
        else:
            trace[triggers] = shift
            triggers += 1
            shift = 0
    return len(row)


@njit(parallel=True)
def scan(first,params,inverses):
    n = len(params)
    summary = np.zeros((n,3,4),np.int32)
    strongest = np.zeros((n,3,3),np.int16)
    fitted = np.zeros((n,3,1024,3),np.int16)
    for i in prange(n):
        inverse = inverses[i]
        s = params[i,1]
        cuts = P if s else 1
        trace = np.empty(len(first),np.int32)
        for m in range(3):
            n_left = cuts if m else 1
            n_mid = cuts if m == 2 else 1
            deepest = 0
            for a in range(n_left):
                for b in range(n_mid):
                    if m:
                        front = inverse[(first[0]+P-a)%P]
                        if m == 2:
                            front = inverse[(front+P-b)%P]
                    else:
                        front = first[0]
                    # The omitted cuts have a first head outside the window.
                    for h in range(K if s else 1):
                        last = (front+P-h)%P if s else 0
                        walked = prefix(first,m,a,b,last,s,inverse,trace)
                        summary[i,m,0] += 1
                        summary[i,m,1] += walked > 0
                        if walked == len(first):
                            slot = summary[i,m,2]
                            summary[i,m,2] += 1
                            if slot < fitted.shape[2]:
                                fitted[i,m,slot,0] = a
                                fitted[i,m,slot,1] = b
                                fitted[i,m,slot,2] = last
                        if walked > deepest:
                            deepest = walked
                            strongest[i,m,0] = a
                            strongest[i,m,1] = b
                            strongest[i,m,2] = last
            summary[i,m,3] = deepest
    return summary,strongest,fitted


def deck_for(mode,cuts,g):
    a,b,c = cuts
    root = list(range(P))
    if mode:
        root = [root[(j+a)%P] for j in g]
    if mode == 2:
        root = [root[(j+b)%P] for j in g]
    return root[c:]+root[:c]


def decode(deck,row,s,g,width):
    deck = deck.copy()
    out = []
    for c in row:
        h = deck.index(c)
        if h >= width:
            break
        out.append(h)
        deck = deck[s:]+deck[:s] if h else [deck[i] for i in g]
    return out


def physical(lengths,i):
    rng = random.Random(116400+i)
    family,s,width = ("FARO82",37,37) if i == 0 else ("INV83",26,42)
    frame = i
    g = trigger(family,s)
    counts = [4+i,7+2*i,12+i]
    warm = [1]*counts[0]+[0]+[1]*counts[1]+[0]+[1]*counts[2]
    deck = list(range(P))
    for h in warm:
        deck = deck[s:]+deck[:s] if h else [deck[j] for j in g]
    cuts = [x*s%P for x in counts]
    assert deck == deck_for(2,cuts,g)
    d = (deck[1]-deck[0])%P
    assert any((deck[t]-deck[0])%P != t*d%P for t in range(P))
    ciphertext,tapes = {},{}
    for name,length in lengths.items():
        heads = [rng.randrange(width) for _ in range(length-frame)]
        out = []
        order = deck.copy()
        for h in heads:
            out.append(order[h])
            order = order[s:]+order[:s] if h else [order[j] for j in g]
        ciphertext[name],tapes[name] = out,heads
    fit = [p for p in lengths if p not in ("W4","E5")]
    return dict(rule=[family,s],deck=deck,warmup=warm,tapes=tapes,raw=ciphertext,
                frame=frame,width=width,fit=fit,reserve=["W4","E5"])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def suite(name,rows,fit,reserve,params,invs):
    t = monotonic()
    summary,deep,fitted = scan(np.array(rows["E1"],np.int32),params,invs)
    assert np.all(summary[:,:,2] <= fitted.shape[2])
    keep = {}
    for i,m in np.argwhere(summary[:,:,2]):
        k,s = map(int,params[i])
        family = NAMES[k]
        g = trigger(family,s)
        for cuts in fitted[i,m,:summary[i,m,2]].tolist():
            deck = deck_for(m,cuts,g)
            assert len(decode(deck,rows["E1"],s,g,K)) == len(rows["E1"])
            if all(len(decode(deck,rows[p],s,g,K)) == len(rows[p]) for p in fit):
                key = (k,s,tuple(deck))
                keep.setdefault(key,dict(rule=[family,s],deck=deck,trigger_count=int(m),cuts=cuts,
                                         reserves={p:decode(deck,rows[p],s,g,K) for p in reserve}))
    best = []
    for m in range(3):
        i = int(np.argmax(summary[:,m,3]))
        family,s = map(int,params[i])
        best.append(dict(depth=int(summary[i,m,3]),rule=[NAMES[family],s],cuts=deep[i,m].tolist()))
    record = dict(seconds=monotonic()-t,totals=summary[:,:,:3].sum(axis=0).tolist(),best=best,
                  witnesses=list(keep.values()))
    print(name,record["seconds"],record["totals"],best,len(keep),flush=True)
    return summary,record


def main():
    set_num_threads(16)
    raw = json.loads(CORPUS.read_bytes())
    names = raw["names"]
    lengths = {p:len(raw["full"][p]) for p in names}
    assert sum(lengths.values()) == 1036
    params = np.array([(i,s) for i in range(len(NAMES)) for s in range(P)],np.int32)
    inv = np.array([np.argsort(trigger(NAMES[i],s)) for i,s in params],np.int32)
    controls = [physical(lengths,i) for i in range(2)]
    arrays,records = {},{}
    for i,c in enumerate(controls):
        name = f"plant-{i}"
        arrays[name],records[name] = suite(name,c["raw"],c["fit"],c["reserve"],params,inv)
        assert any(w["rule"] == c["rule"] and w["deck"] == c["deck"] and
                   all(w["reserves"][p] == c["tapes"][p] for p in c["reserve"])
                   for w in records[name]["witnesses"])
    for head in (0,1):
        name = f"eyes-{head}"
        rows = {p:raw["full"][p][head:] for p in names}
        arrays[name],records[name] = suite(name,rows,names,[],params,inv)
    storage = HERE/"sweep.npz"
    np.savez_compressed(storage,params=params,**arrays)
    upstreams = [HERE.parent/f/entry for f,entry in (
        ("r3_direct_test","run.py"),("r3_k27_seeded_screen","RESULTS.md"))]
    paths = (CORPUS,Path(__file__),HERE/"PLAN.md",storage,*upstreams)
    payload = dict(width=K,families=NAMES,records=records,controls=controls,
                   hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
