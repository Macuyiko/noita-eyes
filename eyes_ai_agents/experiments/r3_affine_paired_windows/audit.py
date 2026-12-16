"""Check the parameter sweep with literal deck orders and linked slot sets."""

import gzip
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
sys.path.insert(0,str(HERE.parent/"r3_reset_segments"))
from audit import inject


def sha(data):
    return hashlib.sha256(data).hexdigest()


def possibilities(x,y,s,u,v,k,supplied=None):
    normal = [(h+s)%P for h in range(P)]
    special = [(u*h+v)%P for h in range(P)]
    cols = list(zip(x,y,strict=True))
    universe = set(range(P))

    def expand(t,deck,requirements,mask):
        if t == len(cols):
            return mask if inject(requirements) else None
        a,b = cols[t]
        choices = (False,True) if a == b else (False,)
        for choice in choices:
            if supplied is not None and choice != bool(supplied>>t&1):
                continue
            allowed = {deck[0]} if choice else set(deck[1:k])
            first = requirements.get(a,universe)&allowed
            second = requirements.get(b,universe)&allowed
            if not first or not second:
                continue
            proposed = requirements | {a:first,b:second}
            update = special if choice else normal
            answer = expand(t+1,[deck[h] for h in update],proposed,mask+(int(choice)<<t))
            if answer is not None:
                return answer
        return None

    return expand(0,list(range(P)),{},0)


def domain(k):
    for s in range(1,P):
        if any((i-s)%P < k for i in range(1,k)):
            continue
        for u in range(1,P):
            available = set((u*j)%P for j in range(k))
            for v in range(1,P):
                if P-v not in available:
                    yield s,u,v


def word_masks(cols,mode,candidate):
    if candidate < 0:
        assert possibilities(*cols,*mode) is None
    else:
        assert possibilities(*cols,*mode,supplied=candidate) == candidate


def check_control(c,windows):
    u,s,v = c["rule"][1],c["rule"][0],c["rule"][2]
    k = c["k"]
    assert c["rule"] == [s,u,v]
    for p,row in c["rows"].items():
        states = {label:i for i,label in enumerate(c["chart"])}
        codec = []
        inv = pow(u,-1,P)
        for label in row[1:]:
            j = states[label]
            assert j < k
            codec.append(j)
            states = {eye:(r-s)%P if j else (r-v)*inv%P for eye,r in states.items()}
        assert codec == c["tapes"][p]
        assert all(a != b for a,b in zip(row[1:],row[2:]))
    for (a,b,l,r),profile in zip(windows,c["masks"],strict=True):
        x,y = c["rows"][a][l:r],c["rows"][b][l:r]
        assert possibilities(x,y,s,u,v,k,profile) == profile
        m = sum((h==0)<<i for i,h in enumerate(c["tapes"][a][l-1:r-1]))
        assert all((h==0) == bool(m>>i&1) for i,h in enumerate(c["tapes"][b][l-1:r-1]))
        assert possibilities(x,y,s,u,v,k,m) == m
    return sum(len(r)-1 for r in c["rows"].values())


def main():
    report = (HERE/"result.json").read_bytes()
    record = json.loads(report)
    for path,h in record["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == h
    rows = json.loads((ROOT/"data/corpus.json").read_bytes())["full"]
    assert sum(map(len,rows.values())) == 1036
    archive = np.load(HERE/"masks.npz")
    checked = 0
    new = {}
    for k in (27,37):
        keys,masks = archive[f"keys{k}"],archive[f"masks{k}"]
        keys2 = [tuple(x) for x in keys.tolist()]
        assert keys2 == list(domain(k))
        table = record["summary"][str(k)]
        assert len(keys2) == table["legal"] and sum(masks[:,-1] >= 0) == table["survivors"]
        assert table["failure"] == [sum(masks[:,j] == -1) for j in range(3)]
        assert not np.any(masks[:,0]==-2)
        assert np.array_equal(masks[:,1]==-2,masks[:,0] == -1)
        assert np.array_equal(masks[:,2]==-2,masks[:,1] < 0)
        with gzip.open(HERE.parent/f"r3_affine_trigger/external{k}.txt.gz","rt") as f:
            previous = {tuple(x[:3]):x[-1] for x in (list(map(int,line.split())) for line in f)}
        assert len(previous) == len(keys2)
        current = [i for i,k0 in enumerate(keys2) if previous[k0] and masks[i,-1] >= 0]
        assert len(current) == table["remaining_both"]
        new[k] = table["n1092_survives"]-len(current)
        samples = set()
        rng = random.Random(116230+k)
        for j in range(3):
            slots = np.flatnonzero(masks[:,j] == -1).tolist()
            samples.update(rng.sample(slots,min(8,len(slots))))
        survivors = np.flatnonzero(masks[:,-1] >= 0).tolist()
        samples.update(rng.sample(survivors,16))
        for i in sorted(samples):
            for (a,b,l,r),mask in zip(record["windows"],masks[i],strict=True):
                if mask != -2:
                    word_masks((rows[a][l:r],rows[b][l:r]),(*keys2[i],k),int(mask))
                    checked += 1
        if k == 27:
            for i,(s,u,v) in enumerate(keys2):
                if 29 <= s <= 35 and (-v*pow(u,-1,P))%P == 2*s:
                    assert masks[i,0] == -1
    controls = sum(check_control(c,record["windows"]) for c in record["controls"])
    payload = dict(status="PASS",result_sha256=sha(report),code_sha256=sha(Path(__file__).read_bytes()),
                   literal_window_checks=checked,physical_control_cells=controls,
                   parameters_rejected_among_N1092_survivors=new)
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
