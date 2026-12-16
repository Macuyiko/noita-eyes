import hashlib
import itertools
import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent/"three_slot_three_attachments"
sys.path.insert(0,str(OLD))

import pool
from ortools.sat.python import cp_model
from pool_bidi import anchored_chart,reverse_kind,reverse_slot
from run import CORPUS,deck_word,digest,read,sha


REFERENCE = OLD/"witness.json"
TIES = HERE.parent/"suffix_ring_all_inside/result.json"


def network(model,body,capacity,known,tag):
    n = len(body)
    mirrored = None
    if known:
        word,third,_ = known
        mirrored = (word[::-1],[reverse_slot(z) for z in third],0)
    with patch.object(pool.cp_model,"CpModel",return_value=model):
        _,ta,aa = pool.build(body,known=known)
        _,tb,ab = pool.build(body[::-1],known=mirrored)
    ia,ib = ([[] for _ in body] for _ in range(2))
    for arcs,counts,incoming in ((aa,capacity,ia),(ab,capacity[:1]+capacity[1:][::-1],ib)):
        for slot,c in enumerate(counts):
            model.add(sum(row[n,slot+1] for row in arcs if (n,slot+1) in row)<=c)
        for i,row in enumerate(arcs):
            for (target,k),lit in row.items():
                if target<n:
                    incoming[target].append((i,k,lit))
    for i in range(n):
        rv = n-1-i
        for k in range(4):
            model.add(ta[i][k]==tb[rv][reverse_kind(k)])
        for (j,k),lit in aa[i].items():
            if j<n:
                model.add(lit==ab[n-1-j].get((rv,reverse_kind(k)),0))
        for (j,k),lit in ab[rv].items():
            if j<n:
                model.add(lit==aa[n-1-j].get((i,reverse_kind(k)),0))
        for k in range(1,4):
            v = reverse_kind(k)
            model.add(aa[i].get((n,k),0)==tb[rv][v]-sum(x for _,t,x in ib[rv] if t==v))
            model.add(ab[rv].get((n,v),0)==ta[i][k]-sum(x for _,t,x in ia[i] if t==k))
    root = []
    for i in range(n):
        first = model.new_bool_var(f"{tag}_root_{i}")
        model.add(first==1-ta[i][0]-sum(x for _,_,x in ia[i]))
        root.append(first)
    return dict(types=ta,arcs=aa,incoming=ia,roots=root)


def ids(model,case,capacity,tag,names,reference):
    n = len(case["types"])
    values = [model.new_int_var(0,40 if names else n,f"{tag}_code_{i}") for i in range(n)]
    ranges = []
    start = 1
    for d in capacity:
        ranges.append((start,start+d-1))
        start += d
    assert start==41
    used = []
    historical = [[],[],[]]
    for i,(value,root,kind,row) in enumerate(zip(values,case["roots"],case["types"],
                                               case["arcs"],strict=True)):
        model.add(value==(0 if names else n)).only_enforce_if(kind[0])
        if not names:
            model.add(value==i).only_enforce_if(root)
        else:
            entry = model.new_int_var_from_domain(cp_model.Domain.from_intervals([[1,40],[41+i,41+i]]),
                                                  f"{tag}_first_name_{i}")
            model.add(entry==value).only_enforce_if(root)
            model.add(entry==41+i).only_enforce_if(~root)
            used.append(entry)
            for k,(a,b) in enumerate(ranges,1):
                model.add_linear_constraint(value,a,b).only_enforce_if(kind[k])
                if reference:
                    introduction = model.new_bool_var(f"{tag}_new_{i}_{k}")
                    model.add_implication(introduction,root)
                    model.add_implication(introduction,kind[k])
                    model.add_bool_or([~root,~kind[k],introduction])
                    model.add(value==a+sum(historical[k-1])).only_enforce_if(introduction)
                    historical[k-1].append(introduction)
        for (j,_),flag in row.items():
            if j<n:
                model.add(value==values[j]).only_enforce_if(flag)
    if names:
        model.add_all_different(used)
    return values


def aligned(model,models,which):
    for group in which:
        for (a,b),(c,d) in itertools.combinations(group,2):
            p,i = a
            q,j = b
            _,s = c
            _,t = d
            for kind in (1,2,3):
                lhs = models[p]["arcs"][i].get((s,kind))
                rhs = models[q]["arcs"][j].get((t,kind))
                if lhs is not None or rhs is not None:
                    model.add((lhs if lhs is not None else 0)==(rhs if rhs is not None else 0))


def canonical(fit,word,recipe):
    order,back = {0:0},{0:0}
    for a,b in zip(fit["word"],word,strict=True):
        assert (a==0)==(b==0) and fit["third"][a]==recipe[b]
        assert order.setdefault(a,b)==b and back.setdefault(b,a)==a
    for slot in range(3):
        left = [i for i in range(1,41) if fit["third"][i]==slot and i not in order]
        right = [i for i in range(1,41) if recipe[i]==slot and i not in back]
        order.update(zip(left,right,strict=True))
    recovered = fit["deck"][:3]+[None]*80
    for a,b in order.items():
        recovered[2*b+1:2*b+3] = fit["deck"][2*a+1:2*a+3]
    assert sorted(recovered)==list(range(83))
    return recovered


def solve(name,bodies,recipe,which,known=None):
    model = cp_model.CpModel()
    capacity = [recipe[1:].count(i) for i in range(3)]
    named = len(bodies)>1
    models = {}
    identities = {}
    for j,(p,ct) in enumerate(bodies.items()):
        pin = (known[p],recipe,0) if known else None
        models[p] = network(model,ct,capacity,pin,p)
        identities[p] = ids(model,models[p],capacity,p,named,j==0)
    for group in which:
        for (p,i),(q,j) in group:
            model.add(identities[p][i]==identities[q][j])
            for a,b in zip(models[p]["types"][i],models[q]["types"][j],strict=True):
                model.add(a==b)
            if p==q:
                assert i<j
                for (after,_),lit in models[p]["arcs"][i].items():
                    if after>j:
                        model.add(lit==0)
                for before,_,lit in models[p]["incoming"][j]:
                    if before<i:
                        model.add(lit==0)
    aligned(model,models,which)
    sat = cp_model.CpSolver()
    sat.parameters.num_search_workers = 1 if known else 16
    sat.parameters.max_time_in_seconds = 15 if known else 60
    sat.parameters.log_search_progress = True
    sat.parameters.log_to_stdout = False
    log = HERE/(name+".log")
    with log.open("x",encoding="utf-8") as out:
        sat.log_callback = out.write
        status = sat.solve(model)
    result = dict(status=sat.status_name(status),time=sat.wall_time,branches=sat.num_branches,
                  conflicts=sat.num_conflicts,log_sha256=sha(log),
                  formula_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        panels = {}
        for p,ct in bodies.items():
            spec = models[p]
            recovered = anchored_chart(pool.actualize(ct,spec["types"],spec["arcs"],sat,None),capacity)
            if named:
                word = [sat.value(a) for a in identities[p]]
            else:
                targets = [iter([i for i in range(1,41) if recipe[i]==slot]) for slot in range(3)]
                book = {0:0}
                for u in sorted(set(recovered["word"])-{0}):
                    book[u] = next(targets[recovered["third"][u]])
                word = [book[u] for u in recovered["word"]]
            deck = canonical(recovered,word,recipe)
            assert deck_word(deck,word,recipe)==ct
            panels[p] = dict(deck=deck,word=word)
        for group in which:
            for (a,i),(b,j) in group:
                assert panels[a]["word"][i]==panels[b]["word"][j]
        result["panels"] = panels
    print(name,result["status"],round(result["time"],2),result["branches"],flush=True)
    return result


def plant(seed,recipe,bodies,which,entries):
    rng = random.Random(seed)
    parent = {(p,i):(p,i) for p,ct in bodies.items() for i in range(len(ct))}

    def root(x):
        while parent[x]!=x:
            x = parent[x]
        return x

    for group in which:
        for a,b in group:
            parent[root(b)] = root(a)
    chosen = {cell:rng.randrange(41) for cell in sorted(set(map(root,parent)))}
    word = {p:[chosen[root((p,i))] for i in range(len(values))] for p,values in bodies.items()}
    decks = {p:entries[p]["deck"] for p in bodies}
    source = {p:deck_word(decks[p],inp,recipe) for p,inp in word.items()}
    return dict(bodies=source,words=word,decks=decks,sha256=digest(x for ct in source.values() for x in ct))


def main():
    witness = read(REFERENCE)
    recipe = witness["recipe"]
    rows = read(CORPUS)["full"]
    assert sum(map(len,rows.values()))==1036
    ties = defaultdict(list)
    for q in read(TIES)["retained"]:
        ties[q["policy"]].append(tuple((p,i-3) for p,i in q["cells"]))
    assert [len(ties[i]) for i in range(3)]==[30,31,32]
    outcomes = []
    for step,(name,names,policy) in enumerate((("h1",("E2",),(0,)),("h23",("E4","E5","W4"),(1,2)))):
        which = [ties[k] for k in policy]
        ct = {p:rows[p][3:] for p in names}
        source = plant(978000+step,recipe,ct,which,witness["panels"])
        pinned = solve(name+"_pinned",source["bodies"],recipe,which,source["words"])
        assert "panels" in pinned
        blind = solve(name+"_blind",source["bodies"],recipe,which)
        item = dict(name=name,policy=policy,source=source,pinned=pinned,blind=blind)
        if "panels" in blind:
            item["eyes"] = solve(name+"_eyes",ct,recipe,which)
        outcomes.append(item)
        refs = (CORPUS,REFERENCE,TIES,HERE/"PLAN.md",Path(__file__),OLD/"pool.py",OLD/"pool_bidi.py")
        (HERE/"result.json").write_text(json.dumps(dict(cases=outcomes,
              hashes={p.relative_to(ROOT).as_posix():sha(p) for p in refs}),separators=(",",":")),
              encoding="utf-8")


if __name__=="__main__":
    main()
