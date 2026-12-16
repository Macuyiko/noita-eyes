import json
import time
from collections import defaultdict, deque

from run import HERE, N927, N, arch, geometry, read, sha

ZERO = (-1,-1)


def node(a,b):
    return (a,b) if a!=b else ZERO


def graph(eqs, policy):
    edges = defaultdict(dict)
    edges[ZERO] = {}
    for i,eq in enumerate(eqs):
        if not policy >> eq["policy"] & 1:
            continue
        a,_,c = eq["left"]
        b,_,d = eq["right"]
        for left,right in [((c,d),(a,b)),((c,a),(d,b))]:
            for x,y in [(left,right),(left[::-1],right[::-1])]:
                p,q = node(*x),node(*y)
                edges[p][q] = i
                edges[q][p] = i
    return edges


def shortest(edges, start):
    paths = {start:[]}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v,i in edges[u].items():
            if v not in paths:
                paths[v] = paths[u] + [[v,i]]
                queue.append(v)
    return paths


def length_mod(m):
    return min(m % N, -m % N)


def analyze(eqs, policy, ring):
    edges = graph(eqs,policy)
    zero_paths = shortest(edges,ZERO)
    restrictions = []
    distances = {}
    if ring:
        q = {c:i for i,c in enumerate(ring)}
        for eq in eqs:
            if policy >> eq["policy"] & 1:
                a,_,c = eq["left"]
                b,_,d = eq["right"]
                assert (q[c]-q[a]-q[d]+q[b]-arch(eq["left"],q)+arch(eq["right"],q))%N == 0
    for a,b in sorted(edges):
        if a>=b:
            continue
        x = (a,b)
        opposite = (b,a)
        to_zero = zero_paths.get(x)
        to_negative = shortest(edges,x).get(opposite)
        residues = [r for r in range(1,N) if
             (to_zero is None or length_mod(r)<=len(to_zero)) and
             (to_negative is None or length_mod(2*r)<=len(to_negative))]
        if ring:
            assert (q[a]-q[b])%N in residues
        if len(residues)==N-1:
            continue
        restrictions.append(dict(labels=x,residues=residues,from_zero=to_zero,to_negative=to_negative))
        if residues:
            distances[x] = {"bound":max(map(length_mod,residues))}
    return dict(graph_nodes=len(edges),restricted=restrictions,empty=sum(not r["residues"] for r in restrictions),
                **geometry(distances))


def main():
    target = HERE/"chain.json"
    assert not target.exists()
    first = read(HERE/"result.json")
    old = read(N927/"result.json")
    sources = read(N927/"sources.json")
    witness = next(case["ring"] for case in old["cases"] if case["label"]=="target2")
    outcomes = []
    for i,record in enumerate(first["results"]):
        begin = time.monotonic()
        cases = []
        for mask in range(1,8):
            ring = sources[i]["ring"] if i<2 else witness if mask==2 else None
            cases.append(dict(policy_mask=mask,**analyze(record["equations"], mask, ring)))
            assert time.monotonic()-begin < 60
        outcomes.append(cases)
        print(i,[(c["policy_mask"],len(c["restricted"]),c["empty"],len(c["overcrowded"])) for c in cases],flush=True)
    target.write_text(json.dumps(dict(outcomes=outcomes,hashes={p:sha(HERE/p) for p in
                     ["CHAIN_PLAN.md","chain.py","result.json"]}),indent=2))


if __name__=="__main__":
    main()
