import hashlib
import itertools
import json
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N927 = HERE.parent / "suffix_ring_jump"
N = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def equations(rows, windows):
    result = []
    for group,(a,p,b,q,n) in enumerate(windows):
        for i in range(1,n):
            left,right = tuple(rows[a][p+i-2:p+i+1]),tuple(rows[b][q+i-2:q+i+1])
            result.append(dict(policy=group,cells=[[a,p+i],[b,q+i]],left=left,right=right))
    return result


def rank_code(eq, powers):
    a,_,c = eq["left"]
    b,_,d = eq["right"]
    return powers[c] - powers[a] - powers[d] + powers[b]


def arch(triple, rank):
    a,b,c = triple
    return int(0 < (rank[b]-rank[a]) % len(rank) < (rank[c]-rank[a]) % len(rank))


def check_ring(rows, eqs, policies, ring):
    rank = {c:i for i,c in enumerate(ring)}
    for e in eqs:
        if e["policy"] not in policies:
            continue
        def u(tri):
            a,_,c = tri
            return (rank[c]-rank[a]) % N - arch(tri,rank)
        assert u(e["left"]) == u(e["right"])
    assert sum(map(len,rows.values()))==1036
    return rank


def sums(eqs):
    powers = [1 << (4*i) for i in range(N)]
    target = {powers[y]-powers[x]:(x,y) for x in range(N) for y in range(N) if x!=y}
    codes = [rank_code(e,powers) for e in eqs]
    results = [{} for i in range(8)]
    counts = []
    begin = time.monotonic()
    for width in [1,2,3]:
        hits = 0
        for ids in itertools.combinations(range(len(eqs)),width):
            policy = 0
            for i in ids:
                policy |= 1 << eqs[i]["policy"]
            for directions in itertools.product([-1,1],repeat=width-1):
                signs = (1,*directions)
                key = sum(codes[i]*sign for i,sign in zip(ids,signs))
                endpoints = target.get(key)
                if endpoints is None:
                    continue
                hits += 1
                rhs = Counter()
                for i,sign in zip(ids,signs):
                    for c,weight in [(eqs[i]["left"],sign),(eqs[i]["right"],-sign)]:
                        if c[0]!=c[2]:
                            rhs[c] += weight
                lower = sum(min(0,c) for c in rhs.values())
                upper = sum(max(0,c) for c in rhs.values())
                x,y = endpoints
                if x>y:
                    x,y = y,x
                    signs = tuple(-s for s in signs)
                    lower,upper = -upper,-lower
                for mask in range(1,8):
                    if mask & policy != policy:
                        continue
                    measure = max(-lower,upper)
                    earlier = results[mask].get((x,y))
                    if earlier is None or measure < earlier["bound"]:
                        results[mask][x,y] = dict(labels=[x,y], signed_ties=list(zip(ids,signs)),
                            interval=[lower,upper], bound=measure)
        counts.append(hits)
        assert time.monotonic()-begin < 60
    return results,counts


def geometry(bounds):
    n = N
    distance = [[(0 if a==b else n//2) for b in range(n)] for a in range(n)]
    for (a,b),record in bounds.items():
        distance[a][b] = distance[b][a] = record["bound"]
    for k in range(n):
        for a in range(n):
            if a==k or distance[a][k]==n//2:
                continue
            for b in range(n):
                distance[a][b] = min(distance[a][b],distance[a][k]+distance[k][b])
    return dict(implied_pairs=sum(distance[a][b]<n//2 for a in range(n) for b in range(a+1,n)),
                overcrowded=[dict(label=a,radius=r,count=sum(d<=r for d in distance[a]))
                    for a in range(n) for r in range(n//2) if sum(d<=r for d in distance[a])>2*r+1])


def main():
    output = HERE/"result.json"
    assert not output.exists()
    source_path = N927/"sources.json"
    prior_path = N927/"result.json"
    corpus = ROOT/"data/corpus.json"
    rows = read(corpus)["full"]
    prior = read(prior_path)
    plants = read(source_path)
    h2 = next(c["ring"] for c in prior["cases"] if c["label"]=="target2")
    outcomes = []
    for name,data,ring in [("control0",plants[0]["rows"],plants[0]["ring"]),
                           ("control1",plants[1]["rows"],plants[1]["ring"]),("Eyes",rows,None)]:
        assert sum(map(len,data.values()))==1036
        eqs = equations(data,prior["windows"])
        sets,hits = sums(eqs)
        records = []
        for mask in range(1,8):
            bounds = sets[mask]
            relation = geometry(bounds)
            face = ring or (h2 if mask==2 else None)
            if face:
                rank = check_ring(data,eqs,[i for i in range(3) if mask>>i&1],face)
                assert not relation["overcrowded"]
                for (a,b),r in bounds.items():
                    d = (rank[b]-rank[a])%N
                    assert d in {j%N for j in range(r["interval"][0],r["interval"][1]+1)}
            records.append(dict(policy_mask=mask,bounds=list(bounds.values()),**relation))
        outcomes.append(dict(dataset=name,hits_per_width=hits,equations=eqs,policies=records))
        print(name,hits,[(r["policy_mask"],len(r["bounds"]),r["implied_pairs"],len(r["overcrowded"]))
                        for r in records],flush=True)
    paths = [source_path,prior_path,corpus,HERE/"PLAN.md",HERE/"run.py"]
    output.write_text(json.dumps(dict(results=outcomes,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths},
        input_ring_hashes=[hashlib.sha256(bytes(x)).hexdigest() for x in [plants[0]["ring"],plants[1]["ring"],h2]]),indent=2))


if __name__=="__main__":
    main()
