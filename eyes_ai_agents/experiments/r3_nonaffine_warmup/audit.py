"""Independent rotation enumeration and in-place card-state replay."""

import hashlib
import json
from pathlib import Path
from time import monotonic

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P,K = 83,42
FAMILIES = ("SWAP01","REV27","REV37","REV_TAIL","FARO82","MONGEAN","INV83")


def definition(name,step):
    step = int(step)
    if name == "SWAP01":
        order = [1,0]+list(range(2,P))
        return [(r+step)%P for r in order]
    if name == "MONGEAN":
        return list(range(82,-1,-2))+list(range(1,82,2))
    if name in ("REV27","REV37"):
        size = int(name[-2:])
        return [((size-1-r if r < size else r)+step)%P for r in range(P)]
    out = []
    for col in range(P):
        r = (col+step)%P
        if name == "REV_TAIL":
            y = r if r < 41 else 123-r
        elif name == "FARO82":
            y = 0 if r == 0 else (r+1)//2 if r%2 else 41+r//2
        else:
            assert name == "INV83"
            y = pow(r,P-2,P)
        out.append(y)
    assert sorted(out) == list(range(P))
    return out


@njit(inline="always")
def literal_view(path,current,pre,table,m,c,last,stride):
    live = False
    shift = last
    for t,index in enumerate(path):
        if live:
            r = current[index]
        elif m == 3:
            r = table[(pre[index]+P-c)%P]
        else:
            r = pre[index]
        pos = (r+P-shift)%P
        if pos >= K:
            return t
        if pos:
            shift = (shift+stride)%P
        else:
            if live:
                for j in range(len(current)):
                    current[j] = table[(current[j]+P-shift)%P]
            elif m == 3:
                for j in range(len(current)):
                    x = table[(pre[j]+P-c)%P]
                    current[j] = table[(x+P-shift)%P]
            else:
                for j in range(len(current)):
                    current[j] = table[(pre[j]+P-shift)%P]
            shift = 0
            live = True
    return len(path)


@njit(parallel=True)
def independent(labels,path,params,perms,min_count,max_count):
    result = np.zeros((len(params),max_count-min_count+1,4),np.int32)
    for j in prange(len(params)):
        stride = params[j,1]
        steps = P if stride else 1
        inverse = perms[j]
        init = np.empty(len(labels),np.int32)
        scratch = np.empty_like(init)
        for count in range(min_count,max_count+1):
            slot = count-min_count
            for a in range(steps if count else 1):
                for b in range(steps if count >= 2 else 1):
                    for i,c in enumerate(labels):
                        u = inverse[(c+P-a)%P] if count else c
                        init[i] = inverse[(u+P-b)%P] if count >= 2 else u
                    for c in range(steps if count == 3 else 1):
                        first = init[path[0]]
                        if count == 3:
                            first = inverse[(first+P-c)%P]
                        for last in range(steps):
                            if (first+P-last)%P >= K:
                                result[j,slot,0] += stride == 0
                                continue
                            result[j,slot,0] += 1
                            result[j,slot,1] += 1
                            n = literal_view(path,scratch,init,inverse,count,c,last,stride)
                            result[j,slot,2] += n == len(path)
                            result[j,slot,3] = max(result[j,slot,3],n)
    return result


def replay_start(rule,cuts):
    family,stride = rule
    move = definition(family,stride)
    deck = list(range(P))
    for cut in cuts[:-1]:
        deck = deck[cut:]+deck[:cut]
        deck = [deck[j] for j in move]
    tail = cuts[-1]
    return deck[tail:]+deck[:tail]


def read(row,deck,rule,width):
    result = []
    d = deck.copy()
    name,s = rule
    lookup = definition(name,s)
    for c in row:
        j = d.index(c)
        if j >= width:
            break
        result.append(j)
        d = [d[r] for r in lookup] if j == 0 else d[s:]+d[:s]
    return result


def shorter_generates(deck,rule):
    move = definition(*rule)
    identity = list(range(P))
    front = [identity]+[
        [(j+a)%P for j in move] for a in range(P)
    ]
    tail = [
        [d[(j+b)%P] for j in move]
        for d in front[1:] for b in range(P)
    ]
    for pre in front+tail:
        c = pre.index(deck[0])
        if pre[c:]+pre[:c] == deck:
            return True
    return False


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name):
    raw = (HERE/f"{name}.json").read_bytes()
    result = json.loads(raw)
    for path,h in result["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == h
    return result,sha(raw)


def census(row,params,archive,min_count,max_count):
    physical = tuple(FAMILIES[i] for i,s in params)
    inverses = np.array([np.argsort(definition(n,s)) for n,(_,s) in zip(physical,params)],np.int32)
    labels = sorted(set(row))
    translated = np.array([labels.index(c) for c in row],np.int32)
    result = independent(np.array(labels,np.int32),translated,params,inverses,min_count,max_count)
    assert np.array_equal(result,archive),np.argwhere(result != archive)[:8]
    return result.size


def main():
    set_num_threads(16)
    target = json.loads((ROOT/"data/corpus.json").read_bytes())
    assert sum(len(target["full"][n]) for n in target["names"]) == 1036
    full_params = np.array([(i,s) for i in range(len(FAMILIES)) for s in range(P)],np.int32)
    result,h = load("result")
    arrays = np.load(HERE/"sweep.npz")
    assert np.array_equal(full_params,arrays["params"])
    checked = 0
    body = 0
    for name,entry in result["records"].items():
        start = monotonic()
        if name.startswith("plant"):
            control = result["controls"][int(name[-1])]
            rows = control["raw"]
            deck = list(range(P))
            move = definition(*control["rule"])
            for h0 in control["warmup"]:
                s = control["rule"][1]
                deck = [deck[j] for j in move] if h0 == 0 else deck[s:]+deck[:s]
            assert deck == control["deck"] and control["warmup"].count(0) == 2
            for n,row in rows.items():
                assert read(row,deck,control["rule"],control["width"]) == control["tapes"][n]
                body += len(row)
            assert len(entry["witnesses"]) == 1
            w = entry["witnesses"][0]
            assert w["rule"] == control["rule"] and w["deck"] == deck
            assert w["reserves"] == {p:control["tapes"][p] for p in control["reserve"]}
        else:
            rows = {p:target["full"][p][int(name[-1]):] for p in target["names"]}
            assert not entry["witnesses"]
        checked += census(rows["E1"],full_params,arrays[name],0,2)
        for count,item in enumerate(entry["best"]):
            cuts = item["cuts"][:count]+item["cuts"][-1:]
            depth = read(rows["E1"],replay_start(item["rule"],cuts),item["rule"],K)
            assert len(depth) == item["depth"]
        print(name,monotonic()-start,flush=True)
    three,t = load("three")
    extended = np.load(HERE/"three.npz")
    assert np.array_equal(full_params,extended["parameters"])
    for name,entry in three["target"].items():
        start = monotonic()
        rows = {p:target["full"][p][int(name[-1]):] for p in target["names"]}
        # Numba may need the long pass even after the generator returned.
        checked += census(rows["E1"],full_params,extended[name][:,None,:],3,3)
        depth,family,s,cuts = entry["best"]
        assert len(read(rows["E1"],replay_start((family,s),cuts),(family,s),K)) == depth
        assert entry["totals"][2] == 0 and not entry["witnesses"]
        print(name,"three",monotonic()-start,flush=True)
    control = three["control"]
    rule,cuts = control["rule"],control["cuts"]
    assert control["deck"] == replay_start(rule,cuts)
    assert not shorter_generates(control["deck"],rule)
    for p,row in control["rows"].items():
        assert read(row,control["deck"],rule,37) == control["inputs"][p]
        body += len(row)
    witness = control["fit"]["witnesses"]
    assert len(witness) == 1 and witness[0]["deck"] == control["deck"]
    assert witness[0]["held"] == {p:control["inputs"][p] for p in control["reserve"]}
    checked += census(control["rows"]["E1"],
                      np.array([[FAMILIES.index(rule[0]),rule[1]]],np.int32),
                      extended["control"][:,None,:],3,3)
    audit = dict(status="PASS",result_sha256=h,extension_sha256=t,code_sha256=sha(Path(__file__).read_bytes()),
                 census_values=checked,control_cells=body)
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit,flush=True)


if __name__ == "__main__":
    main()
