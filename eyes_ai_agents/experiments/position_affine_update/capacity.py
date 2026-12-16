"""Exact meaning count after imposing each frozen alignment policy."""
import json

import numpy as np
from numba import njit, prange, set_num_threads

from run import HERE, CORPUS, PROSE, P, plant, sha


def links():
    groups = []
    copies = [(1,34),(1,64),(2,39),(2,74),(0,34)]
    groups.append([(copies[0][0], copies[0][1]+i, p, t+i) for n,(p,t) in enumerate(copies[1:])
                   for i in range(16 if n==3 else 23)])
    groups.append([(7,34+i,8,33+i) for i in range(33)])
    groups.append([(6,68+i,p,t+i) for p,t in ((7,71),(8,69)) for i in range(30)])
    assert list(map(len,groups)) == [85,33,60]
    return groups


@njit
def find(parent, a):
    while parent[a] != a:
        a = parent[a]
    return a


@njit
def merge(parent, card, edges, n, groups):
    remaining = n
    for edge in edges:
        x, y, group = edge
        if not (groups & (1 << group)):
            continue
        a, b = find(parent,card[x]), find(parent,card[y])
        if a != b:
            parent[b] = a
            remaining -= 1
    return remaining


@njit(parallel=True)
def capacities(features, edges):
    results = np.empty((P-1,P,P,4),dtype=np.uint8)
    for i in prange(P-1):
        xx, term, clock = features[i]
        identities = np.empty(xx.size, dtype=np.int16)
        for u in range(P):
            base = (xx+u*term) % P
            for w in range(P):
                for j in range(xx.size):
                    identities[j] = (base[j]+w*clock[j])%P
                parent = np.arange(P,dtype=np.int16)
                train = merge(parent,identities,edges,P,1)
                results[i,u,w,0] = train
                results[i,u,w,1] = merge(parent.copy(),identities,edges,train,2)
                results[i,u,w,2] = merge(parent.copy(),identities,edges,train,4)
                results[i,u,w,3] = merge(parent,identities,edges,train,6)
    return results


def scan(rows, cut, groups):
    coords = sorted({(p,t-cut) for links in groups for a,i,b,j in links for p,t in ((a,i),(b,j))})
    indexes = {c:i for i,c in enumerate(coords)}
    edges = np.array([(indexes[a,i-cut],indexes[b,j-cut],g)
                      for g,links in enumerate(groups) for a,i,b,j in links],dtype=np.int64)
    features = np.empty((P-1,3,len(coords)),dtype=np.int64)
    for lam in range(1,P):
        vals = {}
        for p,row in enumerate(rows):
            m,s,h = 1,0,0
            for t,x in enumerate(row):
                vals[p,t] = (m*x%P,s,h)
                m,s,h = m*lam%P,(s+m*x)%P,(h+m)%P
        features[lam-1] = np.array([vals[c] for c in coords]).T
    table = capacities(features,edges)
    flat = table.reshape(-1,4)
    summary = []
    for col in flat.T:
        best = int(col.max())
        summary.append(dict(maximum=best, best_count=int(np.count_nonzero(col==best)),
                            at_least_27=int(np.count_nonzero(col>=27)),
                            at_least_37=int(np.count_nonzero(col>=37))))
    chosen = flat[flat[:,0]==flat[:,0].max(),3]
    return dict(rows=rows, cut=cut, capacities=summary, train_best_joint=[int(chosen.min()),int(chosen.max())],
                table_sha256=sha(table.tobytes())), table


def source_with_links(text, lengths, start, cut, groups):
    begin = [start]
    for n in lengths:
        begin.append(begin[-1]+n)
    parent = list(range(begin[-1]-start))
    # Different edge groups can overlap, so copy from the final component root.
    for links in groups:
        for a,i,b,j in links:
            x, y = begin[a]-start+i-cut, begin[b]-start+j-cut
            while parent[x] != x:
                x = parent[x]
            while parent[y] != y:
                y = parent[y]
            parent[y] = x
    sequence = []
    for i in range(len(parent)):
        while parent[i] != i:
            i = parent[i]
        sequence.append(text[start+i])
    return text[:start]+"".join(sequence)+text[begin[-1]:]


def main():
    set_num_threads(12)
    source = " ".join(PROSE.read_text(encoding="utf-8").upper().split())
    payload = json.loads(CORPUS.read_bytes())
    full = [payload["full"][n] for n in payload["names"]]
    groups = links()
    result = {}
    for cut, start, key in ((0,190_000,[3,12,48]),(1,216_000,[73,59,19])):
        rows = [r[cut:] for r in full]
        lengths = list(map(len,rows))
        amended = source_with_links(source,lengths,start,cut,groups)
        control,truth = plant(amended,lengths,start,113510+cut,key)
        # Validate equality at the plaintext level before using the control.
        for word in groups:
            assert all(truth["plaintext"][a][i-cut]==truth["plaintext"][b][j-cut] for a,i,b,j in word)
        for name, target in ((f"plant-{cut}",control),(f"eyes-{cut}",rows)):
            case, all_keys = scan(target,cut,groups)
            if name.startswith("plant"):
                lam,u,w = key
                case["truth"] = truth
                case["true_capacities"] = all_keys[lam-1,u,w].tolist()
                assert case["true_capacities"][3] >= len(set("".join(truth["plaintext"])))
            result[name] = case
            print(name,case["capacities"],case["train_best_joint"],case.get("true_capacities"),flush=True)
    out=dict(hashes={p.name:sha(p.read_bytes()) for p in (CORPUS,PROSE,HERE/"run.py",HERE/"capacity.py")},
             links=groups,cases=result)
    (HERE/"capacity.json").write_text(json.dumps(out,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
