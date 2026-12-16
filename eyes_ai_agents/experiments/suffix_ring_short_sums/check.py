import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signed_certificate(eq, certificate):
    q, e = Counter(), Counter()
    mask = 0
    for i, sign in certificate:
        item = eq[i]
        mask |= 1<<item["policy"]
        for word, weight in [(item["left"],sign),(item["right"],-sign)]:
            a,b,c = word
            q[a] -= weight
            q[c] += weight
            if a!=c:
                e[a,b,c] += weight
    rank = {k:v for k,v in q.items() if v}
    return rank,[sum(v for v in e.values() if v<0),sum(v for v in e.values() if v>0)],mask


def check_sums(eqs, policies, saved):
    powers = [11**i for i in range(N)]
    differences = {powers[x]-powers[y] for x in range(N) for y in range(N) if x!=y}
    rows = []
    for i in range(len(eqs)):
        row,_,_ = signed_certificate(eqs,[(i,1)])
        rows.append(sum(powers[k]*v for k,v in row.items()))
    expect = [sum(x in differences for x in rows),
              sum(v in differences for a,b in itertools.combinations(rows,2) for v in (a+b,a-b)),
              sum(v in differences for a,b,c in itertools.combinations(rows,3) for v in (a+b+c,a+b-c,a-b+c,a-b-c))]
    assert expect==saved
    for p in policies:
        for b in p["bounds"]:
            a,c = b["labels"]
            rank,interval,mask = signed_certificate(eqs,b["signed_ties"])
            assert rank=={a:-1,c:1} and interval==b["interval"] and mask&p["policy_mask"]==mask
            assert max(map(abs,interval))==b["bound"]
        assert not p["overcrowded"]


def check_chain(eqs, record):
    graph = defaultdict(set)
    for i,eq in enumerate(eqs):
        if not (record["policy_mask"]>>eq["policy"] & 1):
            continue
        a,_,c = eq["left"]
        b,_,d = eq["right"]
        for x,y,z,w in [(c,d,a,b),(c,a,d,b),(d,c,b,a),(a,c,b,d)]:
            head = None if x==y else (x,y)
            tail = None if z==w else (z,w)
            graph[head].add(tail)
            graph[tail].add(head)
    graph.setdefault(None,set())
    def depth(start, stop):
        seen = set()
        frontier = {start}
        radius = 0
        while frontier:
            if stop in frontier:
                return radius
            seen |= frontier
            frontier = set.union(set(),*(graph[u] for u in frontier))-seen
            radius += 1
        return N
    expected = []
    for a,b in sorted(v for v in graph if v is not None and v[0]<v[1]):
        z = depth((a,b),None)
        s = depth((a,b),(b,a))
        allowed = [i for i in range(1,N) if min(i,N-i)<=z and min((2*i)%N,(-2*i)%N)<=s]
        if len(allowed)<N-1:
            expected.append(([a,b],allowed,z,s))
    opened = [(x["labels"],x["residues"],
               len(x["from_zero"]) if x["from_zero"] is not None else N,
               len(x["to_negative"]) if x["to_negative"] is not None else N) for x in record["restricted"]]
    assert opened==expected and not record["empty"] and not record["overcrowded"]


def main():
    base, chain = (read(HERE/name) for name in ["result.json","chain.json"])
    for path,data in [(ROOT,base),(HERE,chain)]:
        for f,h in data["hashes"].items():
            assert sha(path/f)==h
    rows = read(ROOT/"data/corpus.json")["full"]
    src = read(HERE.parent/"suffix_ring_jump/sources.json")
    for sample, case, extra in zip([src[0]["rows"],src[1]["rows"],rows],base["results"],chain["outcomes"],strict=True):
        assert sum(map(len,sample.values()))==1036
        for eq in case["equations"]:
            for cell,triple in zip(eq["cells"],[eq["left"],eq["right"]]):
                panel,t = cell
                assert sample[panel][t-2:t+1]==triple
        check_sums(case["equations"],case["policies"],case["hits_per_width"])
        for policy in extra:
            check_chain(case["equations"],policy)
    full = chain["outcomes"][-1][-1]
    assert len(full["restricted"])==27 and full["implied_pairs"]==48
    audit = dict(status="PASS", short_counts=[r["hits_per_width"] for r in base["results"]],
                 target_bound_pairs=27, target_implied_pairs=48, result_sha256=sha(HERE/"result.json"),
                 chain_sha256=sha(HERE/"chain.json"), checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__=="__main__":
    main()
