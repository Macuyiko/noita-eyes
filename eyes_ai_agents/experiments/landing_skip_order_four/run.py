import hashlib
import itertools
import json
import random
import runpy
import subprocess
import time
from collections import defaultdict
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
POLICY = HERE.parent/"suffix_ring_all_inside/result.json"
PRIOR = HERE.parent/"landing_skip_pair_ownership/run.py"
CHECKER = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
P = 83
PAIR = {pair:i for i,pair in enumerate(itertools.combinations(range(P),2),1)}
TOTAL = len(PAIR)+P
helpers = runpy.run_path(str(PRIOR))
Partition,read,verify_book,emit,cycle_length,literal_data = (
    helpers[name] for name in ("Partition","read","verify_book","emit","cycle_length","literal_data"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def q(a,b):
    return PAIR[tuple(sorted((a,b)))]


def fixed(a):
    return len(PAIR)+a+1


def selector(a,b,c):
    return q(a,c) if a!=c else fixed(a)


def branch(a,b,c,bit):
    skip = bit if a!=c else not bit
    return ((a,b),(b,c)) if skip else ((a,c),)


def plant(template,ties,k):
    rng = random.Random(969000+k)
    labels = list(range(P))
    rng.shuffle(labels)
    names = {j+1:a for j,a in enumerate(labels)}
    known = []
    for u in range(k):
        raw_map = [21*((layer+1)%4)+(j+(u,u,-u,-u)[layer])%21
                   for layer in range(4) for j in range(21)]
        b = raw_map[0]
        c = raw_map[b]
        d = raw_map[c]
        assert raw_map[d]==0
        raw_map[b] = b
        if k==17:
            raw_map[c],raw_map[d] = c,d
        else:
            raw_map[c],raw_map[d] = d,c
        known.append([target for _,target in sorted((names[a],names[b]) for a,b in enumerate(raw_map) if a)])
    verify_book(known)
    assert all(cycle_length(p,a) in (1,2,4) for p in known for a in range(P))
    bits = dict.fromkeys(range(1,TOTAL+1),False)
    for p in known:
        for a,b in enumerate(p):
            if a==b:
                bits[fixed(a)] = True
            elif p[b]!=a:
                bits[q(a,p[b])] = True
    cells = list(literal_data(template))
    tied = Partition(cells)
    for t in ties:
        tied.merge(*map(tuple,t["cells"]))
    codes = {cell:rng.randrange(k) for cell in sorted({tied.find(x) for x in cells})}
    rows = {name:row[:3] for name,row in template.items()}
    inputs = []
    for (panel,i) in cells:
        a,b = rows[panel][-2:]
        u = codes[tied.find((panel,i))]
        c = emit(known[u],a,b)
        assert all(known[u][x]==y for x,y in branch(a,b,c,bits[selector(a,b,c)]))
        rows[panel].append(c)
        inputs.append(u)
    assert len(set(inputs))==k
    return dict(k=k,rows=rows,known=known,inputs=inputs,mode=[v for v,b in bits.items() if b])


def make_groups(rows,ties):
    data = literal_data(rows)
    partition = Partition(set(data.values()))
    for t in ties:
        a,b = map(tuple,t["cells"])
        partition.merge(data[a],data[b])
    groups = defaultdict(list)
    for triple in sorted(set(data.values())):
        groups[partition.find(triple)].append(triple)
    return sorted(groups.values())


def closure(edges):
    out = {}
    into = {}
    for a,b in edges:
        if out.get(a,b)!=b or into.get(b,a)!=a:
            return None
        out[a],into[b] = b,a
    unused = set(out)|set(into)
    for root in sorted(set(out)-set(into)):
        path = [root]
        while path[-1] in out:
            path.append(out[path[-1]])
        if len(path)>4:
            return None
        if len(path)==4:
            out[path[-1]] = root
        unused.difference_update(path)
    while unused:
        start = min(unused)
        current = out[start]
        length = 1
        while current!=start:
            current = out[current]
            length += 1
        if length not in (1,2,4):
            return None
        current = start
        for _ in range(length):
            unused.remove(current)
            current = out[current]
    return out


def map_bits(out):
    for a,b in out.items():
        if a==b:
            yield fixed(a),True
        else:
            yield q(a,b),False
            if b in out:
                c = out[b]
                yield (fixed(a),False) if a==c else (q(a,c),True)


def inspect(groups,bits):
    records = []
    for ids,triples in groups:
        edges = [e for a,b,c in triples for e in branch(a,b,c,bits[selector(a,b,c)])]
        records.append((ids,edges))
    bad = []
    while True:
        active = []
        for ids,edges in records:
            out = closure(edges)
            if out is None:
                bad.append(dict(groups=ids,extra=None))
                continue
            bit = next((i for i,value in map_bits(out) if i in bits and bits[i]!=value),None)
            if bit is not None:
                bad.append(dict(groups=ids,extra=bit))
                continue
            active.append((ids,list(out.items())))
        if not active:
            return bad,[]
        owned = {}
        wrap = Partition(range(len(active)))
        for i,(_,edges) in enumerate(active):
            for edge in edges:
                wrap.merge(owned.setdefault(edge,i),i)
        pending = defaultdict(lambda:([],[]))
        for i,(ids,edges) in enumerate(active):
            previous_ids,previous_edges = pending[wrap.find(i)]
            previous_ids.extend(ids)
            previous_edges.extend(edges)
        if len(pending)==len(active):
            return bad,active
        records = list(pending.values())


def base(ties,mode):
    clauses = set()
    for a,b,c in ties:
        s = selector(a,b,c)
        if a==c:
            clauses.add((s,-q(a,b)))
        else:
            clauses.add((-s,-q(a,b)))
            clauses.add((-s,-q(b,c)))
    result = sorted(clauses)
    if mode is not None:
        result.append((q(25,45) if mode else -q(25,45),))
    return result


def proof(tag,clauses,log):
    cnf = HERE/(tag+".cnf")
    drat = HERE/(tag+".drat")
    verify = HERE/(tag+".verify.log")
    cnf.write_text(f"p cnf {TOTAL} {len(clauses)}\n"+"".join(
        " ".join(map(str,row))+" 0\n" for row in clauses),encoding="ascii",newline="\n")
    lines = log or []
    if not lines or lines[-1].strip()!="0":
        lines.append("0")
    drat.write_text("\n".join(lines)+"\n",encoding="ascii",newline="\n")
    result = subprocess.run([str(CHECKER),str(cnf),str(drat),"-I","-U","-w","-t","20"],
                            capture_output=True,timeout=30)
    verify.write_bytes(result.stdout+result.stderr)
    return dict(status="CHECKED_UNSAT" if result.returncode==0 and b"s VERIFIED" in result.stdout
                else "UNVERIFIED",files={p.name:sha(p) for p in (cnf,drat,verify)})


def solve(tag,groups,mode=None,known=None):
    triples = set(itertools.chain.from_iterable(groups))
    clauses = base(triples,mode)
    starting = len(clauses)
    used = set(clauses)
    scan = [([i],trips) for i,trips in enumerate(groups)]
    known_set = set(known or [])
    known_bits = {} if known is None else {i:i in known_set for i in range(1,TOTAL+1)}
    if known_bits:
        assert not inspect(scan,known_bits)[0]
        assert all(any(known_bits[abs(x)]==(x>0) for x in clause) for clause in clauses)
    checked = []
    deadline = time.monotonic()+30
    with Solver(name="glucose4",bootstrap_with=clauses,with_proof=True) as sat:
        sat.set_phases([-i if i<=len(PAIR) else i for i in range(1,TOTAL+1)])
        for iteration in range(256):
            result = None
            while result is None and time.monotonic()<deadline:
                sat.conf_budget(5000)
                result = sat.solve_limited()
            if result is None:
                return dict(status="WALL_LIMIT",proposals=iteration,cuts=checked,base=starting)
            if result is False:
                return dict(proposals=iteration,cuts=checked,base=starting,**proof(tag,clauses,sat.get_proof()))
            model = {i for i in sat.get_model() if i>0}
            bits = {i:i in model for i in range(1,TOTAL+1)}
            bad,active = inspect(scan,bits)
            if not bad:
                return dict(status="PROJECTION_PASS",proposals=iteration+1,base=starting,
                            cuts=checked,active=len(active),model=sorted(model))
            fresh = 0
            for conflict in bad:
                involved = sorted(set(conflict["groups"]))
                variables = {selector(*triple) for i in involved for triple in groups[i]}
                if conflict["extra"] is not None:
                    variables.add(conflict["extra"])
                block = tuple(-i if bits[i] else i for i in sorted(variables))
                if block in used:
                    continue
                if known_bits:
                    assert any(known_bits[abs(x)]==(x>0) for x in block)
                used.add(block)
                sat.add_clause(list(block))
                clauses.append(block)
                checked.append(dict(clause=block,groups=involved,extra=conflict["extra"]))
                fresh += 1
            assert fresh
    return dict(status="PROPOSAL_LIMIT",proposals=256,cuts=checked,base=starting)


def small():
    n = 5
    states = list(itertools.permutations(range(n),2))
    maps = [p for p in itertools.permutations(range(n))
            if all(cycle_length(p,a) in (1,2,4) for a in range(n))]
    outputs = {p:[emit(p,a,b) for a,b in states] for p in maps}
    count = 0
    for f,g in itertools.combinations(maps,2):
        if any(x==y for x,y in zip(outputs[f],outputs[g],strict=True)):
            continue
        bits = {}
        for p in (f,g):
            for (a,b),c in zip(states,outputs[p],strict=True):
                key = selector(a,b,c)
                mode = p[a]==b if a!=c else p[a]==a
                assert bits.setdefault(key,mode)==mode
        count += 1
    return count


def main():
    rows = read(CORPUS)["full"]
    ties = read(POLICY)["retained"]
    controls = [plant(rows,ties,k) for k in (17,21)]
    checked = []
    cases = [(f"plant{p['k']}",p["rows"],ties,None,p["mode"]) for p in controls]
    cases += [("eyes_free",rows,[],None,None),("eyes_ordinary",rows,ties,False,None),
              ("eyes_skip",rows,ties,True,None)]
    for tag,trace,policy,mode,known in cases:
        groups = make_groups(trace,policy)
        start = time.monotonic()
        receipt = solve(tag,groups,mode,known)
        if known is not None:
            assert receipt["status"]=="PROJECTION_PASS"
        checked.append(dict(tag=tag,groups=groups,pin=mode,wall=time.monotonic()-start,**receipt))
        print(tag,receipt["status"],receipt["proposals"],len(receipt["cuts"]),flush=True)
    keys = (CORPUS,POLICY,PRIOR,HERE/"PLAN.md",CHECKER,Path(__file__))
    with (HERE/"result.json").open("x",encoding="utf-8") as out:
        json.dump(dict(controls=controls,cases=checked,preflight=small(),
            hashes={p.relative_to(ROOT).as_posix():sha(p) for p in keys}),out,separators=(",",":"))


if __name__=="__main__":
    main()
