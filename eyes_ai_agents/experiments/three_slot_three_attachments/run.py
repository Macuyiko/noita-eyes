import hashlib
import itertools
import json
import random
import runpy
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = HERE.parent/"three_slot_two_attachments/run.py"
base = runpy.run_path(str(PREVIOUS))
CORPUS,LABELS,add_panel,decode,anchors,deck_word,read,sha,digest = (
    base[name] for name in ("CORPUS","LABELS","add_panel","decode","anchors","deck_word","read","sha","digest"))


FORESTS = (
    ("star",((0,3),(1,3),(2,3))),
    ("fork_below",((0,2),(1,2),(2,3))),
    ("fork_at_root",((0,1),(1,3),(2,3))),
    ("chain",((0,1),(1,2),(2,3))),
    ("siblings_edge",((0,2),(1,2),(3,4))),
    ("chain_edge",((0,1),(1,2),(3,4))),
    ("disjoint",((0,1),(2,3),(4,5))),
)


def signature(third):
    children = [[] for _ in third]
    roots = []
    for child,z in enumerate(third):
        if not z:
            roots.append(child)
        else:
            p = (z-1)//2
            children[p].append((z%2,child))

    def path(node):
        return tuple(sorted((flag,path(child)) for flag,child in children[node]))

    return tuple(sorted(path(root) for root in roots))


def catalogue():
    seen = set()
    for shape,edges in FORESTS:
        m = 1+max(max(edge) for edge in edges)
        for flags in itertools.product(range(2),repeat=3):
            third = [0]*m
            for (child,parent),flag in zip(edges,flags,strict=True):
                third[child] = 2*parent+1+flag
            tag = signature(third)
            if tag not in seen:
                seen.add(tag)
                yield shape+"_"+"".join("HT"[x] for x in flags),third


def solver(model,name,seconds,workers):
    run = cp_model.CpSolver()
    run.parameters.max_time_in_seconds = seconds
    run.parameters.num_search_workers = workers
    run.parameters.log_search_progress = True
    run.parameters.log_to_stdout = False
    path = HERE/(name+".log")
    with path.open("x",encoding="utf-8") as log:
        run.log_callback = log.write
        status = run.solve(model)
    outcome = dict(status=run.status_name(status),seconds=run.wall_time,
                   branches=run.num_branches,conflicts=run.num_conflicts,
                   model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest(),
                   log_sha256=sha(path))
    return outcome,run


def fit(name,body,third,seconds=12,pins=None):
    model = cp_model.CpModel()
    panel = add_panel(model,body,third,name,pins)
    verdict,sat = solver(model,name,seconds,1 if pins is not None else 16)
    if verdict["status"] in ("OPTIMAL","FEASIBLE"):
        verdict.update(decode(body,third,panel,sat))
    print(name,verdict["status"],round(verdict["seconds"],2),verdict["branches"],flush=True)
    return verdict


def repeats(body):
    return [i for i in range(len(body)-2) if body[i]==body[i+2]]


def plant(n,third,sites,seed):
    rng = random.Random(seed)
    key = list(LABELS)
    rng.shuffle(key)
    expected = anchors(third)
    chart = third+[0]*(41-len(third))
    for trial in range(8):
        word = rng.choices(range(41),k=n)
        for i,fragment in zip(sites,expected,strict=True):
            word[i:i+3] = fragment
        encrypted = deck_word(key,word,chart)
        if repeats(encrypted)==sites:
            return dict(body=encrypted,word=word,deck=key,rejections=trial,
                        trace_sha256=digest(encrypted),input_sha256=digest(word),
                        key_sha256=digest(key+third))
    raise AssertionError("eight source words had extra returns")


def main():
    rows = read(CORPUS)["full"]
    assert sum(map(len,rows.values()))==1036
    all_types = list(catalogue())
    body = rows["W3"][3:]
    sites = repeats(body)
    assert [i+3 for i in sites]==[26,76,94]
    cases = []
    total = 0
    for i,(name,third) in enumerate(all_types):
        if total<300:
            control = plant(len(body),third,sites,977000+i)
            pinned = fit(name+"_pin",control["body"],third,10,control["word"])
            assert "word" in pinned
            blind = fit(name+"_blind",control["body"],third)
            entry = dict(control=control,pinned=pinned,blind=blind)
            total += pinned["seconds"]+blind["seconds"]
            if "word" in blind:
                verdict = fit(name+"_w3",body,third)
                total += verdict["seconds"]
                entry["w3"] = verdict
        else:
            entry = dict(blind=dict(status="UNRUN_BUDGET"))
        cases.append(dict(name=name,third=third,**entry))
        paths = (CORPUS,PREVIOUS,HERE/"PLAN.md",Path(__file__))
        (HERE/"result.json").write_text(json.dumps(dict(cases=cases,catalogue=len(all_types),
            solver_seconds=total,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),
            separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
