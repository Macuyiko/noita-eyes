import itertools
import json
import time
from collections import defaultdict

from pysat.card import CardEnc
from pysat.solvers import Solver

from run import HERE, LABELS, POLICY, helpers, inputs, literal_data, observations, read, selector, sha


def reconstruct(groups,bits,cycles):
    records = [set(edge for a,b,c in group for edge in helpers["branch"](a,b,c,bits[selector(a,b,c)]))
               for group in groups]
    records.extend(set(zip(cycle,cycle[1:]+cycle[:1])) for cycle in cycles)
    while True:
        sources = defaultdict(set)
        grown = False
        for i,group in enumerate(records):
            mapping = dict(group)
            assert len(mapping)==len(group)==len(set(mapping.values()))
            extra = set()
            for a,b in mapping.items():
                if a!=b and b in mapping:
                    c = mapping[b]
                    if c!=a and c in mapping:
                        d = mapping[c]
                        assert len({a,b,c,d})==4
                        assert d not in mapping or mapping[d]==a
                        extra.add((d,a))
            if extra-group:
                group.update(extra)
                grown = True
            for edge in group:
                sources[edge].add(i)
        fusion = [set() for _ in records]
        for owners in sources.values():
            root = min(owners)
            for i in owners-{root}:
                fusion[root].add(i)
                fusion[i].add(root)
        if not any(fusion) and not grown:
            break
        left = set(range(len(records)))
        combined = []
        while left:
            reached = [left.pop()]
            for i in reached:
                next_nodes = fusion[i]&left
                left.difference_update(next_nodes)
                reached.extend(next_nodes)
            combined.append(set().union(*(records[i] for i in reached)))
        records = combined
    final = [dict(sorted(edges)) for edges in sorted(tuple(sorted(r)) for r in records)]
    for mapping in final:
        assert set(mapping)==set(mapping.values())
        assert all(mapping[mapping[mapping[mapping[a]]]]==a for a in mapping)
    return final


def color_maps(groups,k,seconds):
    next_id = len(groups)*k
    by_label = [[i for i,p in enumerate(groups) if a in p] for a in LABELS]
    biggest = max(by_label,key=len)
    if len(biggest)>k:
        return dict(status="LABEL_CLIQUE",size=len(biggest))
    with Solver(name="glucose4") as sat:
        for i in range(len(groups)):
            values = list(range(i*k+1,(i+1)*k+1))
            sat.add_clause(values)
            sat.append_formula([[-a,-b] for a,b in itertools.combinations(values,2)])
        for color,i in enumerate(biggest,1):
            sat.add_clause([i*k+color])
        for i in range(1,k+1):
            for b in by_label:
                cap = CardEnc.atmost([v*k+i for v in b], bound=1, top_id=next_id)
                next_id = max(next_id,cap.nv)
                sat.append_formula(cap.clauses)
        deadline = time.monotonic()+seconds
        found = None
        while found is None and time.monotonic()<deadline:
            sat.conf_budget(5000)
            found = sat.solve_limited()
        if found is not True:
            return dict(status="UNKNOWN" if found is None else "UNSAT_UNVERIFIED",size=len(biggest))
        variables = set(sat.get_model())
    assigned = []
    for i in range(len(groups)):
        c, = (v for v in range(k) if i*k+v+1 in variables)
        assigned.append(c)
    for empty in sorted(set(range(k))-set(assigned)):
        assigned[max(range(len(assigned)),key=lambda j:assigned.count(assigned[j]))] = empty
    assert len(set(assigned))==k
    maps = [{} for _ in range(k)]
    for color,p in zip(assigned,groups,strict=True):
        assert maps[color].keys().isdisjoint(p)
        maps[color].update(p)
    return dict(status="SAT",assignment=assigned,size=len(biggest),maps=maps)


def replay(maps,rows,ties,skips):
    readouts = {}
    for i,p in enumerate(maps):
        assert set(p)==set(p.values())
        for a in p:
            first = p[a]
            assert p[p[p[first]]]==a
            for b in LABELS:
                if b==a:
                    continue
                second = first==b
                c = p[b] if second else first
                assert c!=b and (a,b,c) not in readouts
                readouts[a,b,c]=(i,second)
    decoded = {}
    for position,t in literal_data(rows).items():
        u,skipped = readouts[t]
        assert skipped==(position in skips)
        decoded[position] = u
    assert len(decoded)==1009
    assert all(decoded[tuple(l)]==decoded[tuple(r)] for l,r in (r["cells"] for r in ties))
    return dict(inputs=list(decoded.values()),readout_count=len(readouts))


def reserve_fixed(maps):
    unavailable = {a for p in maps for a in p if p[p[a]]==a}
    rows = {i:sorted(set(LABELS)-p.keys()-unavailable) for i,p in enumerate(maps) if len(p)%2==0}
    inverse = {}

    def extend(i,seen):
        for a in rows[i]:
            if a in seen:
                continue
            seen.add(a)
            if a not in inverse or extend(inverse[a],seen):
                inverse[a]=i
                return True
        return False

    for i in sorted(rows,key=lambda i:(len(rows[i]),i)):
        reached = set()
        if not extend(i,reached):
            hall = {i,*(inverse[a] for a in reached)}
            assert {a for j in hall for a in rows[j]}==reached and len(hall)>len(reached)
            return dict(status="HALL_FAILURE",left=sorted(hall),right=sorted(reached))
    matches = sorted((i,a) for a,i in inverse.items())
    assert len(matches)==len(rows)
    return dict(status="SAT",assignments=matches)


def main():
    artifact = HERE/"pack.json"
    packs = read(artifact)["cases"]
    ties = read(POLICY)["retained"]
    receipts = []
    for spec,packing in zip(inputs(),packs,strict=True):
        name,groups,rows,skips,plant = spec
        assert name==packing["case"] and packing["complete"]
        resolved = reconstruct(groups,observations(rows,skips),packing["runs"][-1]["history"])
        assert len(resolved)==packing["runs"][-1]["groups"]
        attempt = color_maps(resolved,37,30)
        record = dict(name=name,groups=resolved,**attempt)
        if attempt["status"]=="SAT":
            maps = attempt["maps"]
            record["replay"] = replay(maps,rows,ties,skips)
            fixed = reserve_fixed(maps)
            record["fixed"] = fixed
            if fixed["status"]=="SAT":
                added = [p.copy() for p in maps]
                for code,a in fixed["assignments"]:
                    added[code][a] = a
                record["extended_trace"] = replay(added,rows,ties,skips)
                record["remaining"] = sum(83-len(p) for p in added)
        print(name,attempt["status"],attempt["size"],record.get("remaining"),
              record.get("fixed",{}).get("status"),flush=True)
        receipts.append(record)
    refs = (artifact,HERE/"COLOR_PLAN.md",HERE/"color.py")
    (HERE/"color.json").write_text(json.dumps(dict(cases=receipts,hashes={p.name:sha(p) for p in refs}),
                                     separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
