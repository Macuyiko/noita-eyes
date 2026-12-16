"""Extend the warm-up census to three occurrences of the fixed trigger."""

import json
import random
from pathlib import Path
from time import monotonic

import numpy as np
from numba import njit, prange, set_num_threads

from run import CORPUS, HERE, K, NAMES, P, decode, sha, trigger


@njit(inline="always")
def initial_slot(c,a,b,d,inverse):
    x = inverse[(c+P-a)%P]
    y = inverse[(x+P-b)%P]
    return inverse[(y+P-d)%P]


@njit(inline="always")
def advance(row,a,b,d,last,s,inverse,recorded):
    normal,seen = 0,0
    for i,c in enumerate(row):
        r = (initial_slot(c,a,b,d,inverse)+P-last)%P
        for t in range(seen):
            r = inverse[(r+P-recorded[t])%P]
        head = (r+P-normal)%P
        if head >= K:
            return i
        if head:
            normal = (normal+s)%P
        else:
            recorded[seen] = normal
            seen += 1
            normal = 0
    return len(row)


@njit(parallel=True)
def sweep(first,parameters,inverses):
    summary = np.zeros((len(parameters),4),np.int32)
    best = np.zeros((len(parameters),4),np.int16)
    fits = np.zeros((len(parameters),4096,4),np.int16)
    for i in prange(len(parameters)):
        s = parameters[i,1]
        inverse = inverses[i]
        count = P if s else 1
        trace = np.empty(len(first),np.int32)
        for a in range(count):
            for b in range(count):
                for c in range(count):
                    first_origin = initial_slot(first[0],a,b,c,inverse)
                    for h in range(K if s else 1):
                        last = (first_origin+P-h)%P if s else 0
                        p = advance(first,a,b,c,last,s,inverse,trace)
                        summary[i,0] += 1
                        summary[i,1] += p > 0
                        if p == len(first):
                            j = summary[i,2]
                            if j < fits.shape[1]:
                                fits[i,j] = np.array([a,b,c,last],np.int16)
                            summary[i,2] += 1
                        if p > summary[i,3]:
                            summary[i,3] = p
                            best[i] = np.array([a,b,c,last],np.int16)
    return summary,best,fits


def physical(cuts,g):
    d = list(range(P))
    for offset in cuts[:-1]:
        d = [d[(j+offset)%P] for j in g]
    return d[cuts[-1]:]+d[:cuts[-1]]


def screen(tag,rows,params,train,reserve):
    start = monotonic()
    inv = np.array([np.argsort(trigger(NAMES[i],s)) for i,s in params],np.int32)
    summary,best,fits = sweep(np.array(rows["E1"],np.int32),params,inv)
    assert np.all(summary[:,2] <= fits.shape[1])
    chosen = {}
    for j in np.flatnonzero(summary[:,2]):
        f,s = map(int,params[j])
        g = trigger(NAMES[f],s)
        for cuts in fits[j,:summary[j,2]].tolist():
            deck = physical(cuts,g)
            assert len(decode(deck,rows["E1"],s,g,K)) == len(rows["E1"])
            if all(len(decode(deck,rows[p],s,g,K)) == len(rows[p]) for p in train):
                chosen.setdefault((f,s,tuple(deck)),dict(rule=[NAMES[f],s],deck=deck,cuts=cuts,
                                  held={p:decode(deck,rows[p],s,g,K) for p in reserve}))
    head = int(np.argmax(summary[:,3]))
    f,s = map(int,params[head])
    item = dict(seconds=monotonic()-start,best=[int(summary[head,3]),NAMES[f],s,best[head].tolist()],
                totals=summary[:,:3].sum(axis=0).tolist(),witnesses=list(chosen.values()))
    print(tag,item["seconds"],item["best"],item["totals"],len(chosen),flush=True)
    return summary,item


def main():
    set_num_threads(16)
    raw = json.loads(CORPUS.read_bytes())
    panels = raw["names"]
    assert sum(len(raw["full"][p]) for p in panels) == 1036
    rng = random.Random(116410)
    known = ("MONGEAN",37)
    g = trigger(*known)
    cuts = [11,26,55,31]
    deck = physical(cuts,g)
    fit = [p for p in panels if p not in ("W4","E5")]
    reserve = ["W4","E5"]
    inputs,out = {},{}
    for p in panels:
        tape = [rng.randrange(37) for _ in range(len(raw["full"][p])-1)]
        row = []
        d = deck.copy()
        for h in tape:
            row.append(d[h])
            d = [d[j] for j in g] if not h else d[37:]+d[:37]
        inputs[p],out[p] = tape,row
    limit = np.array([[NAMES.index(known[0]),known[1]]],np.int32)
    control_a,control_r = screen("control",out,limit,fit,reserve)
    assert any(w["deck"] == deck and w["held"] == {p:inputs[p] for p in reserve} for w in control_r["witnesses"])
    parameters = np.array([(i,s) for i in range(len(NAMES)) for s in range(P)],np.int32)
    outputs = {}
    arrays = {"parameters":parameters,"control":control_a}
    for frame in (0,1):
        rows = {p:raw["full"][p][frame:] for p in panels}
        name = f"eyes-{frame}"
        arrays[name],outputs[name] = screen(name,rows,parameters,panels,())
    path = HERE/"three.npz"
    np.savez_compressed(path,**arrays)
    basis = (CORPUS,Path(__file__),HERE/"run.py",HERE/"THREE_PLAN.md",path)
    receipt = dict(target=outputs,control=dict(rule=known,cuts=cuts,deck=deck,inputs=inputs,rows=out,
                                              train=fit,reserve=reserve,fit=control_r),
                   hashes={str(p.relative_to(HERE.parents[1])):sha(p.read_bytes()) for p in basis})
    (HERE/"three.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
