"""Independently verify the full capacity atlas and verify physical shortlists."""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PROSE = ROOT / "experiments/english_grimm_source/en_space.txt"
CONTROLS = ROOT / "experiments/short_lag_resync_audit/controls.json"
Q = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def physical(rows, key):
    l,u,w = key
    decoded = []
    for raw in rows:
        forward = list(range(Q))
        result = []
        for r in raw:
            result.append(forward[r])
            permutation = [(l*t+u*r+w)%Q for t in range(Q)]
            forward = [forward[i] for i in permutation]
        decoded.append(result)
    return decoded


def scores(rows,decoded,cut):
    seen = set()
    counts = [Counter(),Counter()]
    for p,(raw,out) in enumerate(zip(rows,decoded,strict=True)):
        prefix = ()
        for t,x in enumerate(raw):
            prefix += (x,)
            if t+cut > 30 and t and prefix not in seen and out[t-1]!=out[t]:
                counts[p>=7][out[t-1],out[t]] += 1
            seen.add(prefix)
    train,reserve=counts
    return sum(v*(v-1)//2 for v in train.values()), sum(v*train[k] for k,v in reserve.items())


@njit(parallel=True)
def independent_capacity(data, edges):
    output = np.empty((82,83,83,4),dtype=np.uint8)
    for lam in prange(82):
        for u in range(83):
            for w in range(83):
                labels = np.empty(data.shape[1],dtype=np.int16)
                for i in range(len(labels)):
                    a,b,c=data[lam,i]
                    labels[i] = (a+u*b+w*c)%83
                for scope in range(4):
                    parent = np.arange(83,dtype=np.int16)
                    cap = 83
                    for g,i,j in edges:
                        if g and g != scope and scope != 3:
                            continue
                        a,b=labels[i],labels[j]
                        while a != parent[a]:
                            parent[a] = parent[parent[a]]
                            a = parent[a]
                        while b != parent[b]:
                            parent[b] = parent[parent[b]]
                            b = parent[b]
                        if a!=b:
                            parent[max(a,b)]=min(a,b)
                            cap-=1
                    output[lam,u,w,scope]=cap
    return output


def atlas(rows, cut, groups):
    raw = [(p,t-cut) for group in groups for a,i,b,j in group for p,t in ((a,i),(b,j))]
    reach = list(dict.fromkeys(raw))
    lookup = {word:i for i,word in enumerate(reach)}
    links = np.array([(g,lookup[a,i-cut],lookup[b,j-cut]) for g,group in enumerate(groups)
                      for a,i,b,j in group],dtype=np.int16)
    coefficients = np.empty((82,len(reach),3),dtype=np.int64)
    for l in range(1,83):
        terms = [pow(l,t,83) for t in range(max(map(len,rows)))]
        geom = [0,*np.cumsum(terms,dtype=np.int64)%83]
        polys = [[0,*np.cumsum([a*x for a,x in zip(terms,row)],dtype=np.int64)%83] for row in rows]
        for j,(p,t) in enumerate(reach):
            coefficients[l-1,j]=terms[t]*rows[p][t]%83,polys[p][t],geom[t]
    return independent_capacity(coefficients,links)


def spot(rows, cut, groups, key):
    out = physical(rows,key)
    records = []
    for g in ((),(1,),(2,),(1,2)):
        parts = [{i} for i in range(83)]
        for part in (0,*g):
            for a,i,b,j in groups[part]:
                x,y=out[a][i-cut],out[b][j-cut]
                lx=next(s for s in parts if x in s)
                ly=next(s for s in parts if y in s)
                if lx is not ly:
                    parts.remove(ly)
                    lx.update(ly)
        records.append(len(parts))
    return records


def check_plant(rows,truth):
    assert truth["codes"] == physical(rows,truth["key"])
    assert truth["chart_sha256"] == sha("".join(truth["chart"]).encode())
    for raw,codes,text in zip(rows,truth["codes"],truth["plaintext"],strict=True):
        assert text == "".join(truth["chart"][i] for i in codes)
        assert all(a!=b for a,b in zip(raw,raw[1:]))
        l,u,w=truth["key"]
        deck=list(range(Q))
        for r,c in zip(raw,codes,strict=True):
            assert deck.index(c)==r
            deck=deck[u*r+w:]+deck[:u*r+w] if u*r+w<Q else (
                deck[(u*r+w)%Q:]+deck[:(u*r+w)%Q])
            deck=[deck[l*j%Q] for j in range(Q)]


def main():
    set_num_threads(12)
    raw, cap = (HERE/"result.json").read_bytes(), (HERE/"capacity.json").read_bytes()
    rank, capacity = json.loads(raw),json.loads(cap)
    for p in (CORPUS, PROSE, HERE/"run.py"):
        assert capacity["hashes"][p.name] == rank["hashes"][p.name] == sha(p.read_bytes())
    assert capacity["hashes"]["capacity.py"] == sha((HERE/"capacity.py").read_bytes())
    assert rank["hashes"]["controls.json"] == sha(CONTROLS.read_bytes())
    corpus = json.loads(CORPUS.read_bytes())
    names = corpus["names"]
    original = [corpus["full"][n] for n in names]
    assert [len(row) for row in original] == [99,103,118,102,137,124,119,120,114]
    fixtures = {x["seed"]:[x["full"][n] for n in names] for x in json.loads(CONTROLS.read_bytes())[:8]}
    for rows in fixtures.values():
        for a,b in zip(original,rows,strict=True):
            assert a[:4]==b[:4] and a[-1]==b[-1] and Counter(zip(a,a[1:]))==Counter(zip(b,b[1:]))
        assert original[6][68:102]==rows[6][68:102] and original[7][71:105]==rows[7][71:105]
    checked = 0
    for name, case in rank["cases"].items():
        rows,cut = case["rows"],case["cut"]
        assert case["settings"]==564898 and len(case["shortlist"])==16
        assert list(map(len,rows))==[len(row)-cut for row in original]
        if name.startswith("eyes"):
            assert rows == [r[cut:] for r in original]
        elif name.startswith("control"):
            assert rows == [r[cut:] for r in fixtures[int(name.split("-")[-1])]]
        else:
            check_plant(rows,case["truth"])
            assert case["shortlist"][0]["key"]==case["truth"]["key"] and case["ties"]==1
        for entry in case["shortlist"]:
            assert sha(bytes(entry["key"]))==entry["key_sha256"]
            decoded=physical(rows,entry["key"])
            assert scores(rows,decoded,cut)==(entry["score"],entry["transfer"])
            if "truth" in case:
                assert sum(x==y for a,b in zip(decoded[7:],case["truth"]["codes"][7:],strict=True)
                           for x,y in zip(a,b,strict=True)) == entry["reserved_exact"]
            checked += 1
    expected = [[(1,k,1,k+30) for k in range(34,57)] +
                [(1,k,2,k+shift) for shift in (5,40) for k in range(34,57)] +
                [(1,k,0,k) for k in range(34,50)],
                [(7,k,8,k-1) for k in range(34,67)],
                [(6,k,p,k+shift) for p,shift in ((7,3),(8,1)) for k in range(68,98)]]
    groups=[list(map(tuple,p)) for p in capacity["links"]]
    assert groups==expected
    for name,case in capacity["cases"].items():
        rows,cut=case["rows"],case["cut"]
        if name.startswith("eyes"):
            assert rows == [r[cut:] for r in original]
        else:
            check_plant(rows,case["truth"])
            text=case["truth"]["plaintext"]
            assert all(text[a][i-cut]==text[b][j-cut] for group in groups for a,i,b,j in group)
        matrix=atlas(rows,cut,groups)
        assert sha(matrix.tobytes())==case["table_sha256"]
        flat=matrix.reshape(-1,4)
        result=[]
        for col in flat.T:
            best=int(col.max())
            result.append(dict(maximum=best,best_count=int((col==best).sum()),
                               at_least_27=int((col>=27).sum()),at_least_37=int((col>=37).sum())))
        assert result==case["capacities"]
        from_train=flat[flat[:,0]==flat[:,0].max(),3]
        assert [int(from_train.min()),int(from_train.max())]==case["train_best_joint"]
        randomizer=random.Random(113555)
        keys=[(randomizer.randrange(1,83),randomizer.randrange(83),randomizer.randrange(83)) for _ in range(8)]
        if "truth" in case:
            keys.append(tuple(case["truth"]["key"]))
        for l,u,w in keys:
            assert spot(rows,cut,groups,(l,u,w))==matrix[l-1,u,w].tolist()
        print(name, result[-1], flush=True)
    receipt=dict(status="PASS", result_sha256=sha(raw), capacity_sha256=sha(cap),
                 shortlist_replays=checked, capacity_rows=len(capacity["cases"])*564898,
                 audit_sha256=sha(Path(__file__).read_bytes()))
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt)


if __name__=="__main__":
    main()
