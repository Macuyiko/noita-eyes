import hashlib
import itertools
import json
import random
import time
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
ARCHIVE = HERE.parent/"three_slot_xgak_tree/near_star.json"
LABELS = range(83)


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(values):
    return hashlib.sha256(bytes(values)).hexdigest()


def chart(side):
    return [3 if side=="head" else 4]+[0]*40


def deck_word(deck,word,third):
    out = []
    deck = list(deck)
    for u in word:
        h,t,z = 2*u+1,2*u+2,third[u]
        out.append(deck[h])
        deck[t],deck[h],deck[z] = deck[h],deck[z],deck[t]
    return out


def next_equal(values):
    next_seen = {}
    result = [len(values)]*len(values)
    for i in range(len(values)-1,-1,-1):
        current = values[i]
        result[i] = next_seen.get(current,len(values))
        next_seen[current] = i
    return result


def special_dest(side,u,s):
    h,t,z = 2*u+1,2*u+2,chart(side)[u]
    return t if s==h else h if s==z else z if s==t else s


def recurrence(word,side):
    n = len(word)
    next_input = next_equal(word)
    first = [[n]*5 for _ in range(n+2)]
    predicted = [n]*n
    for i in range(n-1,-1,-1):
        u = word[i]
        if u>1:
            first[i] = [next_input[i],*first[i+1][1:]]
            predicted[i] = first[next_input[i]+1][0]
        else:
            first[i] = [i if s==2*u+1 else first[i+1][special_dest(side,u,s)]
                        for s in range(5)]
            predicted[i] = first[i+1][2*u+2]
    return predicted,first


def recover_deck(word,body,side):
    origin = deck_word(LABELS,word,chart(side))
    known = {}
    target = {}
    for a,b in zip(origin,body,strict=True):
        assert known.setdefault(a,b)==b and target.setdefault(b,a)==a
    free_origin = sorted(set(LABELS)-known.keys())
    free_labels = sorted(set(LABELS)-target.keys())
    known.update(zip(free_origin,free_labels,strict=True))
    deck = [known[a] for a in LABELS]
    assert sorted(deck)==list(LABELS)
    assert deck_word(deck,word,chart(side))==body
    return deck,len(free_origin)


def build(body,side,pins):
    n = len(body)
    following = next_equal(body)
    model = cp_model.CpModel()
    kinds = [[model.new_bool_var(f"class_{i}_{u}") for u in range(3)] for i in range(n)]
    route = [[model.new_int_var(i,n,f"at_{i}_{s}") for s in range(5)] for i in range(n)]
    route.append([n]*5)
    incoming = [[] for _ in range(n)]
    arcs = []
    ends = []
    anchor = [0,0,1] if side=="head" else [1,0,0]
    for i in range(n-2):
        if following[i]==i+2:
            for k,u in enumerate(anchor):
                model.add(kinds[i+k][u]==1)
        else:
            model.add_bool_or([~kinds[i+k][u] for k,u in enumerate(anchor)])
    for i,types in enumerate(kinds):
        model.add_exactly_one(types)
        for u in (0,1):
            use = types[u]
            for s in range(5):
                target = i if s==2*u+1 else route[i+1][special_dest(side,u,s)]
                model.add(route[i][s]==target).only_enforce_if(use)
            model.add(route[i+1][2*u+2]==following[i]).only_enforce_if(use)
        for s in range(1,5):
            model.add(route[i][s]==route[i+1][s]).only_enforce_if(types[2])
        j_max = n-1 if following[i]==n else following[i]-2
        choices = {}
        for j in range(i+1,j_max+1):
            pick = model.new_bool_var(f"arc_{i}_{j}")
            choices[j] = pick
            incoming[j].append(pick)
            model.add_implication(pick,kinds[j][2])
            model.add(route[i][0]==j).only_enforce_if(pick)
            model.add(route[j+1][0]==following[i]).only_enforce_if(pick)
        if following[i]==n:
            terminal = model.new_bool_var(f"end_{i}")
            choices[n] = terminal
            ends.append(terminal)
            model.add(route[i][0]==n).only_enforce_if(terminal)
        model.add(sum(choices.values())==types[2])
        arcs.append(choices)
    for occupied in incoming:
        model.add_at_most_one(occupied)
    model.add(sum(ends)<=39)
    if pins is not None:
        target = next_equal(pins)
        for i,u in enumerate(pins):
            model.add(kinds[i][min(u,2)]==1)
            if u>=2:
                model.add(arcs[i][target[i]]==1)
    return model,kinds,arcs,route


def trace_choices(kinds,arcs,solver):
    n = len(kinds)
    word = []
    successors = {}
    for i,row in enumerate(kinds):
        code, = (u for u,var in enumerate(row) if solver.value(var))
        word.append(code if code<2 else None)
        if code==2:
            successors[i], = (j for j,l in arcs[i].items() if solver.value(l))
    inner = set(successors.values())-{n}
    roots = sorted(set(successors)-inner)
    assert len(roots)<=39
    for code,root in enumerate(roots,2):
        while root<n:
            assert word[root] is None
            word[root] = code
            root = successors[root]
    assert all(x is not None for x in word)
    next_input = next_equal(word)
    assert all(next_input[i]==j for i,j in successors.items())
    return word,successors


def solve(case,body,side,seconds,pins=None):
    started = time.monotonic()
    model,kinds,arcs,route = build(body,side,pins)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 16 if pins is None else 1
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    stats = dict(model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest(),
                 variables=len(model.proto.variables),constraints=len(model.proto.constraints),
                 distinct=len(set(body)))
    path = HERE/(case+".log")
    with path.open("x",encoding="utf-8") as logs:
        solver.log_callback = logs.write
        result = solver.solve(model)
    notes = dict(status=solver.status_name(result),stats=stats,wall=time.monotonic()-started,
                 solver_time=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts,
                 log_sha256=sha(path))
    if result in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        word,choices = trace_choices(kinds,arcs,solver)
        after,predicted = recurrence(word,side)
        assert after==next_equal(body)
        assert all([solver.value(x) for x in constraint]==row for constraint,row in zip(
            route[:-1],predicted[:-2],strict=True))
        deck,free_count = recover_deck(word,body,side)
        notes.update(word=word,deck=deck,absent_cards=free_count,
                     generic_uses=len(set(word)-{0,1}),next=choices)
    return notes


def control(side,anchors):
    saved = [r["source"] for r in read(ARCHIVE)["cases"] if r["source"]
             and r["source"]["side"]==side][0]
    work = saved["inputs"]["W3"].copy()
    deck = saved["decks"]["W3"]
    triple = [0,0,1] if side=="head" else [1,0,0]
    for i in anchors:
        work[i:i+3] = triple
    body = deck_word(deck,work,chart(side))
    assert [i for i in range(len(body)-2) if body[i]==body[i+2]]==anchors
    return dict(body=body,word=work,deck=deck,
                key_sha256=digest(deck+chart(side)),input_sha256=digest(work),source_sha256=digest(body))


def preflight():
    checked = 0
    rng = random.Random(975000)
    for side in ("head","tail"):
        for size in range(8):
            for word in itertools.product(range(4),repeat=size):
                assert recurrence(word,side)[0]==next_equal(deck_word(LABELS,word,chart(side)))
                checked += 1
        for _ in range(64):
            word = [rng.randrange(41) for _ in range(83)]
            assert recurrence(word,side)[0]==next_equal(deck_word(LABELS,word,chart(side)))
            checked += 1
    return checked


def main():
    raw = read(CORPUS)["full"]
    assert sum(map(len,raw.values()))==1036
    body = raw["W3"][3:]
    anchors = [i for i in range(len(body)-2) if body[i]==body[i+2]]
    assert [i+3 for i in anchors]==[26,76,94]
    tests = preflight()
    cases = []
    for side in ("head","tail"):
        source = control(side,anchors)
        assert len(source["body"])==len(body)
        pinned = solve(f"{side}_pinned",source["body"],side,10,source["word"])
        print(side,"pinned",pinned["status"],round(pinned["wall"],3),flush=True)
        assert "word" in pinned
        blind = solve(f"{side}_blind",source["body"],side,60)
        print(side,"blind",blind["status"],round(blind["wall"],3),blind["branches"],flush=True)
        item = dict(side=side,source=source,pinned=pinned,blind=blind)
        if "word" in blind:
            actual = solve(f"{side}_eyes",body,side,60)
            print(side,"eyes",actual["status"],round(actual["wall"],3),actual["branches"],flush=True)
            item["eyes"] = actual
        cases.append(item)
        paths = (CORPUS,ARCHIVE,HERE/"PLAN.md",Path(__file__))
        (HERE/"result.json").write_text(json.dumps(dict(cases=cases,preflight=tests,body=len(body),
            hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
