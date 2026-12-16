import hashlib
import itertools
import json
import random
import runpy
import time
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent/"three_slot_return_routing/run.py"
previous = runpy.run_path(str(OLD))
CORPUS,LABELS,deck_word,next_equal,read,sha,digest = (
    previous[k] for k in ("CORPUS","LABELS","deck_word","next_equal","read","sha","digest"))


def shapes():
    graphs = {"chain":((0,1),(1,2)), "siblings":((0,2),(1,2)), "disjoint":((0,1),(2,3))}
    for name,edges in graphs.items():
        sides = itertools.product(range(2),repeat=2) if name=="chain" else (
            (0,0),(0,1),(1,1))
        for flags in sides:
            third = [0]*(1+max(x for e in edges for x in e))
            for (child,parent),side in zip(edges,flags,strict=True):
                third[child] = 2*parent+1+side
            suffix = "".join("HT"[i] for i in flags)
            yield f"{name}_{suffix}",third


def anchors(third):
    words = []
    for child,s in enumerate(third):
        if not s:
            continue
        parent = (s-1)//2
        words.append([child,child,parent] if s%2 else [parent,child,child])
    return words


def maps(third):
    slots = 2*len(third)+1
    result = []
    for u,z in enumerate(third):
        h,t = 2*u+1,2*u+2
        p = list(range(slots))
        p[h],p[t],p[z] = z,h,t
        result.append([p.index(s) for s in range(slots)])
    return result


def recurrence(word,third):
    n,m = len(word),len(third)
    following = next_equal(word)
    physical = maps(third)
    slots = 2*m+1
    times = [[n]*slots for _ in range(n+2)]
    next_read = [n]*n
    for i in range(n-1,-1,-1):
        u = word[i]
        if u>=m:
            times[i] = [following[i],*times[i+1][1:]]
            next_read[i] = times[following[i]+1][0]
        else:
            times[i] = [i if s==2*u+1 else times[i+1][physical[u][s]] for s in range(slots)]
            next_read[i] = times[i+1][2*u+2]
    return next_read,times


def recover(word,body,third):
    chart = third+[0]*(41-len(third))
    outputs = deck_word(LABELS,word,chart)
    align = {}
    inverse = {}
    for a,b in zip(outputs,body,strict=True):
        assert align.setdefault(a,b)==b and inverse.setdefault(b,a)==a
    align.update(zip(sorted(set(LABELS)-align.keys()),sorted(set(LABELS)-inverse.keys()),strict=True))
    out = [align[a] for a in LABELS]
    assert deck_word(out,word,chart)==body
    return out


def add_panel(model,body,third,tag,pins=None):
    n,m = len(body),len(third)
    slots = 2*m+1
    request = next_equal(body)
    state = [[model.new_int_var(i,n,f"{tag}t_{i}_{s}") for s in range(slots)]
             for i in range(n)] + [[n]*slots]
    types = [[model.new_bool_var(f"{tag}k_{i}_{u}") for u in range(m+1)] for i in range(n)]
    incoming = [[] for _ in body]
    outgoing = []
    ends = []
    anchor_words = anchors(third)
    for i in range(n-2):
        possible = [[types[i+k][u] for k,u in enumerate(word)] for word in anchor_words]
        if request[i]==i+2:
            witness = []
            for j,lits in enumerate(possible):
                enable = model.new_bool_var(f"{tag}return_{i}_{j}")
                model.add_bool_and(lits).only_enforce_if(enable)
                witness.append(enable)
            model.add_bool_or(witness)
        else:
            for lits in possible:
                model.add_bool_or([~x for x in lits])
    physical = maps(third)
    for i,row in enumerate(types):
        model.add_exactly_one(row)
        generic = row[m]
        for u,perm in enumerate(physical):
            for s in range(slots):
                out = i if s==2*u+1 else state[i+1][perm[s]]
                model.add(state[i][s]==out).only_enforce_if(row[u])
            model.add(state[i+1][2*u+2]==request[i]).only_enforce_if(row[u])
        for s in range(1,slots):
            model.add(state[i][s]==state[i+1][s]).only_enforce_if(generic)
        picks = {}
        max_j = n-1 if request[i]==n else request[i]-2
        for j in range(i+1,max_j+1):
            a = model.new_bool_var(f"{tag}arc_{i}_{j}")
            picks[j] = a
            incoming[j].append(a)
            model.add_implication(a,types[j][m])
            model.add(state[i][0]==j).only_enforce_if(a)
            model.add(state[j+1][0]==request[i]).only_enforce_if(a)
        if request[i]==n:
            a = model.new_bool_var(f"{tag}end_{i}")
            picks[n] = a
            ends.append(a)
            model.add(state[i][0]==n).only_enforce_if(a)
        model.add(sum(picks.values())==generic)
        outgoing.append(picks)
    for occ in incoming:
        model.add_at_most_one(occ)
    model.add(sum(ends)<=41-m)
    if pins is not None:
        following = next_equal(pins)
        for i,u in enumerate(pins):
            model.add(types[i][min(u,m)]==1)
            if u>=m:
                model.add(outgoing[i][following[i]]==1)
    return dict(types=types,outgoing=outgoing,incoming=incoming,state=state)


def decode(body,third,panel,sat):
    n,m = len(body),len(third)
    word = [None]*n
    successor = {}
    for i,row in enumerate(panel["types"]):
        u, = (a for a,b in enumerate(row) if sat.value(b))
        if u<m:
            word[i] = u
        else:
            successor[i], = (j for j,a in panel["outgoing"][i].items() if sat.value(a))
    ridges = sorted(set(successor)-set(successor.values()))
    assert len(ridges)<=41-m
    for u,start in enumerate(ridges,m):
        while start<n:
            assert word[start] is None
            word[start] = u
            start = successor[start]
    assert all(u is not None for u in word)
    rec,times = recurrence(word,third)
    assert rec==next_equal(body)
    assert all([sat.value(x) for x in a]==b for a,b in zip(panel["state"],times[:-1],strict=True))
    return dict(word=word,deck=recover(word,body,third),generic=len(ridges))


def solver(model,tag,seconds,workers):
    engine = cp_model.CpSolver()
    engine.parameters.max_time_in_seconds = seconds
    engine.parameters.num_search_workers = workers
    engine.parameters.log_search_progress = True
    engine.parameters.log_to_stdout = False
    path = HERE/(tag+".log")
    with path.open("x",encoding="utf-8") as handle:
        engine.log_callback = handle.write
        result = engine.solve(model)
    return dict(status=engine.status_name(result),solver_time=engine.wall_time,
                branches=engine.num_branches,conflicts=engine.num_conflicts,
                model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest(),
                vars=len(model.proto.variables),constraints=len(model.proto.constraints),
                log_sha256=sha(path)),engine


def run_case(tag,body,third,seconds,known=None):
    start = time.monotonic()
    m = cp_model.CpModel()
    p = add_panel(m,body,third,tag,known)
    outcome,sat = solver(m,tag,seconds,16 if known is None else 1)
    if outcome["status"] in ("OPTIMAL","FEASIBLE"):
        outcome.update(decode(body,third,p,sat))
    outcome["wall"] = time.monotonic()-start
    return outcome


def planted(n,third,at,seed):
    rng = random.Random(seed)
    slots = list(LABELS)
    rng.shuffle(slots)
    words = anchors(third)
    assert len(words)==2 and len(at)==3
    for i in range(8):
        word = [rng.randrange(41) for _ in range(n)]
        for j,start in enumerate(at):
            word[start:start+3] = words[j%2]
        output = deck_word(slots,word,third+[0]*(41-len(third)))
        if [a for a,b in enumerate(next_equal(output)) if b==a+2 and b<n]==at:
            return dict(word=word,body=output,deck=slots,attempt=i+1,
                        key_sha256=digest(slots+third),trace_sha256=digest(output),
                        word_sha256=digest(word))
    raise AssertionError("all eight proposed control traces contain an unintended return")


def preflight():
    rng = random.Random(976099)
    for _,third in shapes():
        n = len(third)
        book = third+[0]*(41-n)
        words = list(itertools.product(range(n+1),repeat=3))
        words.extend([rng.choices(range(41),k=100) for _ in range(25)])
        for word in words:
            ct = deck_word(LABELS,word,book)
            assert recurrence(word,third)[0]==next_equal(ct)
    return True


def main():
    corpus = read(CORPUS)["full"]
    assert sum(map(len,corpus.values()))==1036
    assert preflight()
    body = corpus["W3"][3:]
    positions = [i for i in range(len(body)-2) if body[i]==body[i+2]]
    assert [i+3 for i in positions]==[26,76,94]
    results = []
    for index,(name,third) in enumerate(shapes()):
        source = planted(len(body),third,positions,976000+index)
        pinned = run_case(name+"_pinned",source["body"],third,10,source["word"])
        assert "word" in pinned
        blind = run_case(name+"_blind",source["body"],third,20)
        print(name,"blind",blind["status"],round(blind["wall"],2),blind["branches"],flush=True)
        fit = dict(name=name,third=third,source=source,pinned=pinned,blind=blind)
        if "word" in blind:
            real = run_case(name+"_eyes",body,third,20)
            print(name,"eyes",real["status"],round(real["wall"],2),real["branches"],flush=True)
            fit["eyes"] = real
        results.append(fit)
        refs = (CORPUS,OLD,HERE/"PLAN.md",Path(__file__))
        (HERE/"result.json").write_text(json.dumps(dict(cases=results,preflight=True,body=len(body),
            hashes={p.relative_to(ROOT).as_posix():sha(p) for p in refs}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
