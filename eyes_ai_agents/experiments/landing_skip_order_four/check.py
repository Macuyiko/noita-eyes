import itertools
import json
from collections import defaultdict

from run import CORPUS, HERE, POLICY, ROOT, TOTAL, fixed, q, read, selector, sha


def merge_and_close(edges):
    mapping = dict(edges)
    if len(set(edges))!=len(mapping) or len(set(mapping.values()))!=len(mapping):
        return None
    finish = {}
    for a in mapping:
        b = a
        path = [a]
        for _ in range(4):
            if b not in mapping:
                if len(path)==4:
                    finish[b] = a
                break
            b = mapping[b]
            if b in path:
                if b!=a or len(path) not in (1,2,4):
                    return None
                break
            path.append(b)
        else:
            return None
    mapping.update(finish)
    if len(set(mapping.values()))!=len(mapping):
        return None
    return mapping


def forensic(groups,bits):
    active = []
    implied = bits.copy()
    for group in groups:
        need = []
        for a,b,c in group:
            mode = bits[selector(a,b,c)]
            if mode==(a!=c):
                need.extend(((a,b),(b,c)))
            else:
                need.append((a,c))
        active.append(need)
    while True:
        copies = {}
        relation = [set() for _ in active]
        maps = []
        for i,edges in enumerate(active):
            out = merge_and_close(edges)
            if out is None:
                return False
            maps.append(out)
            for a,b in out.items():
                if (a,b) in copies:
                    other = copies[a,b]
                    relation[i].add(other)
                    relation[other].add(i)
                else:
                    copies[a,b] = i
                requirements = [(fixed(a),True)] if a==b else [(q(a,b),False)]
                if a!=b and b in out:
                    c = out[b]
                    requirements.append((fixed(a),False) if a==c else (q(a,c),True))
                for var,val in requirements:
                    if implied.setdefault(var,val)!=val:
                        return False
        if not any(relation):
            return True
        pending = set(range(len(active)))
        active = []
        while pending:
            comp = {pending.pop()}
            paths = list(comp)
            for u in paths:
                for v in relation[u]-comp:
                    comp.add(v)
                    paths.append(v)
            pending.difference_update(comp)
            active.append(list(itertools.chain.from_iterable(maps[x].items() for x in sorted(comp))))


def verify_controls(controls,ties,full):
    verified = []
    for plant in controls:
        codebook = plant["known"]
        known = set(plant["mode"])
        assert all(sorted(p)==list(range(83)) for p in codebook)
        inverse = [{v:i for i,v in enumerate(p)} for p in codebook]
        by_state = {}
        for a,b in itertools.permutations(range(83),2):
            unique = {}
            for i,p in enumerate(codebook):
                assert p[p[p[p[a]]]]==a
                skip = p[a]==b
                c = p[b] if skip else p[a]
                assert c!=b and c not in unique
                unique[c] = i
                rev = inverse[i]
                assert (rev[b] if rev[c]==b else rev[c])==a
                if a!=c:
                    assert (q(a,c) in known)==skip
                else:
                    assert (fixed(a) in known)==(p[a]==a)
            by_state[a,b] = unique
        codes = {}
        for name,row in plant["rows"].items():
            assert len(row)==len(full[name]) and row[:3]==full[name][:3]
            for i in range(3,len(row)):
                a,b,c = row[i-2:i+1]
                codes[name,i] = by_state[a,b][c]
        assert len(codes)==1009 and list(codes.values())==plant["inputs"]
        assert all(codes[tuple(left)]==codes[tuple(right)]
                   for left,right in (t["cells"] for t in ties))
        verified.append(dict(k=len(codebook),source_sha256=digest(
            x for row in plant["rows"].values() for x in row),
            key_sha256=digest(x for p in codebook for x in p),
            inputs_sha256=digest(codes.values())))
    return verified


def digest(values):
    import hashlib
    return hashlib.sha256(bytes(values)).hexdigest()


def book_counts(k):
    allowed = [(m,v) for m in range(k+1) for v in range(84)
               if m<=v*(v-1)//2 and 3*k-2*m+v<=83]
    if not allowed:
        return dict(k=k,necessary_budget="UNSAT")
    return dict(k=k,min_transposition_codes=min(m for m,v in allowed),
                min_transposition_labels=min(v for m,v in allowed))


def verify_partition(rows,ties,record):
    data = {(panel,i):tuple(row[i-2:i+1]) for panel,row in rows.items()
            for i in range(3,len(row))}
    links = {triple:set() for triple in data.values()}
    for t in ties:
        a,b = (data[tuple(cell)] for cell in t["cells"])
        links[a].add(b)
        links[b].add(a)
    remaining = set(links)
    groups = set()
    while remaining:
        first = remaining.pop()
        walked = [first]
        for node in walked:
            found = remaining & links[node]
            walked.extend(found)
            remaining.difference_update(found)
        groups.add(tuple(sorted(walked)))
    assert groups=={tuple(map(tuple,g)) for g in record}


def main():
    a,b = (read(HERE/name) for name in ("result.json","minima.json"))
    assert all(sha(ROOT/path)==value for path,value in a["hashes"].items())
    paths = [HERE/"result.json",CORPUS,POLICY,HERE/"minima.py",HERE/"MINIMA_PLAN.md"]
    assert b["hashes"]=={p.name:sha(p) for p in paths}
    ties = read(POLICY)["retained"]
    full = read(CORPUS)["full"]
    raw = {(name,i):tuple(row[i-2:i+1]) for name,row in full.items() for i in range(3,len(row))}
    controls = verify_controls(a["controls"],ties,full)
    traces = [p["rows"] for p in a["controls"]] + [full,full,full]
    for case,trace in zip(a["cases"],traces,strict=True):
        assert case["status"]=="PROJECTION_PASS"
        verify_partition(trace,[] if case["tag"]=="eyes_free" else ties,case["groups"])
        known = set(case["model"])
        gs = case["groups"]
        assert forensic(gs,{i:i in known for i in range(1,TOTAL+1)})
        for cut in case["cuts"]:
            assumption = {abs(lit):lit<0 for lit in cut["clause"]}
            assert len(assumption)==len(cut["clause"])
            assert not forensic([gs[i] for i in cut["groups"]],assumption)
    minimum = []
    for trial,case in zip(a["cases"][-2:],b["cases"],strict=True):
        assert trial["tag"]==case["name"] and trial["pin"]==case["pin"]
        flipped = {cell for cell,(x,_,y) in raw.items() if x!=y and {x,y}=={25,45}}
        if not trial["pin"]:
            flipped.clear()
        flags = defaultdict(set)
        for cell,t in raw.items():
            flags[selector(*t)].add(cell)
        scenarios = [frozenset(flipped)]
        scenarios.extend(frozenset(flipped | group) for v,group in flags.items()
                         if len(group)==1 and v!=q(25,45))
        passed = set()
        for option in scenarios:
            pins = {}
            for cell,(x,z,y) in raw.items():
                pins[selector(x,z,y)] = ((x==y)!=(cell in option))
            if forensic(trial["groups"],pins):
                passed.add(option)
        assert len(scenarios)==case["checked"]
        assert passed=={frozenset(map(tuple,x["skips"])) for x in case["survivors"]}
        assert min(map(len,passed))==case["minimum"]
        minimum.append(dict(case=case["name"],checked=len(scenarios),best=case["minimum"],
                            passed=len(passed)))
        print(minimum[-1],flush=True)
    budgets = [book_counts(k) for k in (17,21,27,37,42)]
    assert budgets[3]==dict(k=37,min_transposition_codes=18,min_transposition_labels=7)
    ceiling = max(k for k in range(1,84) if "necessary_budget" not in book_counts(k))
    assert ceiling==70
    inputs = (HERE/"result.json",HERE/"minima.json",HERE/"check.py")
    report = dict(status="PASS",controls=controls,minimum=minimum,cycle_budgets=budgets,
                  necessary_alphabet_ceiling=ceiling,
                  hashes={p.name:sha(p) for p in inputs})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
