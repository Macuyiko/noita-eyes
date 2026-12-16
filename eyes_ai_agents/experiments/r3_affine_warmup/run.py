"""Exhaust all affine chart starts and affine R3 update rules."""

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
P = 83
K = 42
INV = np.array([0]+[pow(x,-1,P) for x in range(1,P)],np.int32)


@njit(inline="always")
def progress(row,t,a,b,s,iu,v):
    while t < len(row):
        h = (a*row[t]+b)%P
        if h >= K:
            break
        if h:
            b = b-s
            if b < 0:
                b += P
        else:
            a = (a*iu)%P
            b = ((b+P-v)*iu)%P
        t += 1
    return t


@njit(parallel=True)
def heatmap(row):
    best = np.zeros((P,P-1,P),np.int16)
    fits = np.zeros_like(best)
    deepest_key = np.zeros((P,P-1,P,2),np.int16)
    difference = INV[(row[1]-row[0])%P]
    for i in prange(P*(P-1)):
        s,u = i//(P-1),i%(P-1)+1
        iu = INV[u]
        for v in range(P):
            deepest = 0
            completed = 0
            for h0 in range(K):
                a_move,b_move = (1,s) if h0 else (u,v)
                for h1 in range(K):
                    origin = (a_move*h1+b_move)%P
                    a = ((origin-h0)*difference)%P
                    if not a:
                        continue
                    b = (h0-a*row[0])%P
                    first_b = (b+P-s)%P if h0 else ((b+P-v)*iu)%P
                    first_a = a if h0 else a*iu%P
                    next_b = (first_b+P-s)%P if h1 else ((first_b+P-v)*iu)%P
                    next_a = first_a if h1 else first_a*iu%P
                    d = progress(row,2,next_a,next_b,s,iu,v)
                    if d > deepest:
                        deepest = d
                        deepest_key[s,u-1,v] = np.array([a,b],np.int16)
                    completed += d == len(row)
            best[s,u-1,v] = deepest
            fits[s,u-1,v] = completed
    return best,fits,deepest_key


def literal(row,chart,rule):
    a,b = chart
    s,u,v = rule
    inverse = int(INV[u])
    out = []
    for c in row:
        p = (a*c+b)%P
        if p >= K:
            break
        out.append(p)
        if p:
            b = (b-s)%P
        else:
            a,b = a*inverse%P,(b-v)*inverse%P
    return out


def all_survivors(first,table,rows,names,keep_held):
    output = []
    for s,section in enumerate(table):
        for i,sub in enumerate(section):
            for v,expected in enumerate(sub):
                if not expected:
                    continue
                u = i+1
                rule = (s,u,v)
                reached = 0
                for a in range(1,P):
                    for h in range(K):
                        chart = (a,(h-a*first[0])%P)
                        if len(literal(first,chart,rule)) != len(first):
                            continue
                        reached += 1
                        if all(len(literal(rows[p],chart,rule)) == len(rows[p]) for p in names):
                            output.append(dict(chart=chart,rule=rule,reserved={
                                p:literal(rows[p],chart,rule) for p in keep_held}))
                assert reached == expected
    return output


def control(lengths,case):
    rng = random.Random(116300+case)
    k = (27,42)[case]
    s,u,v = [(32,5,2),(42,2,82)][case]
    rule = (s,u,v)
    warm = [0]+[rng.randrange(k) for _ in range(36+case*13)]
    assert 0 in warm
    state = list(range(P))
    for h in warm:
        state = [state[(j+s)%P if h else (u*j+v)%P] for j in range(P)]
    forward = (state[1]-state[0])%P
    a = pow(forward,-1,P)
    chart = (a,-a*state[0]%P)
    tapes,rows = {},{}
    framing = (case+1)%2
    common = [rng.randrange(k),rng.randrange(k)]
    # Keep the anchoring observation distinct even if the recipe permits doubles.
    q0 = common[0]
    q1 = (common[1]+s)%P if q0 else (u*common[1]+v)%P
    if q0 == q1:
        common[1] = (common[1]+1)%k
    for p,n in lengths.items():
        tape = common+[rng.randrange(k) for _ in range(n-framing-2)]
        current = state.copy()
        ciphertext = []
        for h in tape:
            ciphertext.append(current[h])
            current = [current[(j+s)%P if h else (u*j+v)%P] for j in range(P)]
        tapes[p] = tape
        rows[p] = ciphertext
    train = [p for p in rows if p not in ("W4","E5")]
    return dict(width=k,warmup=warm,rule=rule,chart=chart,frame=framing,rows=rows,
                tapes=tapes,train=train,reserve=["W4","E5"])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sweep(name,rows,train,held):
    first = rows["E1"]
    assert first[0] != first[1]
    t = monotonic()
    depth,fits,charts = heatmap(np.array(first,np.int32))
    elapsed = monotonic()-t
    maximum = int(depth.max())
    start = tuple(int(x) for x in np.argwhere(depth == maximum)[0])
    parameters = (start[0],start[1]+1,start[2])
    witnesses = all_survivors(first,fits,rows,train,held)
    result = dict(seconds=elapsed,maximum=maximum,best_rule=parameters,best_chart=charts[start].tolist(),
                  full_e1_charts=int(fits.sum()),rules=len(depth.flatten()),witnesses=witnesses)
    print(name,elapsed,maximum,result["full_e1_charts"],len(witnesses),flush=True)
    return result,depth,fits


def main():
    set_num_threads(16)
    raw = json.loads(CORPUS.read_bytes())
    names = raw["names"]
    shapes = {n:len(raw["full"][n]) for n in names}
    assert sum(shapes.values()) == 1036
    controls = [control(shapes,i) for i in range(2)]
    arrays = {}
    entries = {}
    for i,p in enumerate(controls):
        name = f"control-{i}"
        rec,depth,fits = sweep(name,p["rows"],p["train"],p["reserve"])
        assert any(w["rule"] == p["rule"] and w["chart"] == p["chart"] and
                   all(w["reserved"][r] == p["tapes"][r] for r in p["reserve"]) for w in rec["witnesses"])
        entries[name] = rec
        arrays[name+"-depth"],arrays[name+"-fits"] = depth,fits
    for i in (0,1):
        name = f"eyes-{i}"
        rows = {n:raw["full"][n][i:] for n in names}
        rec,depth,fits = sweep(name,rows,names,())
        entries[name] = rec
        arrays[name+"-depth"],arrays[name+"-fits"] = depth,fits
    path = HERE/"sweep.npz"
    np.savez_compressed(path,**arrays)
    files = (CORPUS,Path(__file__),HERE/"PLAN.md",path)
    output = dict(width=K,controls=controls,entries=entries,
                  hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in files})
    (HERE/"result.json").write_text(json.dumps(output,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
