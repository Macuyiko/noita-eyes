import itertools
import json
import random
from unittest.mock import patch

import pool
from pool import actualize
from run import CORPUS,HERE,cp_model,deck_word,read,sha,solver


def add_trace(model,body,word,chart):
    start = len(model.proto.variables)
    known = (word,chart,0) if word is not None else None
    with patch.object(pool.cp_model,"CpModel",return_value=model):
        _,types,arcs = pool.build(body,known=known)
    end = len(model.proto.variables)
    named = {model.proto.variables[i].name:i for i in range(start,end)
             if model.proto.variables[i].name.startswith("first_")}
    n = len(body)
    assert len(named)==3*n
    times = [[model.get_int_var_from_proto_index(named[f"first_{i}_{s}"]) for s in range(3)]
             for i in range(n)]+[[n]*3]
    return types,arcs,times


def extract(value,available,model,tag):
    card = model.new_int_var(0,83,tag)
    model.add_element(value,available,card)
    invisible = model.new_bool_var(tag+"_invisible")
    model.add(card==83).only_enforce_if(invisible)
    model.add(card!=83).only_enforce_if(~invisible)
    return card,invisible


def run_case(tag,bodies,capacities,chart,known=None):
    model = cp_model.CpModel()
    special = [model.new_int_var(0,82,f"ordinary_{i}") for i in range(3)]
    roles = [[model.new_bool_var(f"label_{i}_pool_{s}") for s in range(3)] for i in range(83)]
    used = [model.new_bool_var(f"active_{i}") for i in range(83)]
    heads = [model.new_int_var_from_domain(cp_model.Domain.from_values([i,166+i]),f"head_{i}")
             for i in range(83)]
    tails = [model.new_int_var_from_domain(cp_model.Domain.from_intervals([[0,82],[83+i,83+i]]),
                f"tail_{i}") for i in range(83)]
    roots = [[] for _ in range(83)]
    model.add_all_different([*special,*heads,*tails])
    for a in range(83):
        model.add(sum(roles[a])==used[a])
        model.add(heads[a]==a).only_enforce_if(used[a])
        model.add(heads[a]==166+a).only_enforce_if(~used[a])
        model.add(tails[a]<83).only_enforce_if(used[a])
        model.add(tails[a]==83+a).only_enforce_if(~used[a])
    for s,cap in enumerate(capacities):
        model.add(sum(row[s] for row in roles)<=cap)
    traces = {}
    for p,body in bodies.items():
        types,arcs,times = add_trace(model,body,None if known is None else known[p],chart)
        n = len(body)
        seen = [[] for _ in body]
        owners = [model.new_int_var(0,82,f"{p}_origin_{i}") for i in range(n)]
        for i,row in enumerate(arcs):
            for (j,_),lit in row.items():
                if j<n:
                    seen[j].append(lit)
                    model.add(owners[i]==owners[j]).only_enforce_if(lit)
        extended = body+[83]
        for s,card in enumerate(special):
            label,unused = extract(times[0][s],extended,model,f"{p}_first_{s}")
            model.add(label==card).only_enforce_if(~unused)
        for i,a in enumerate(body):
            initial = model.new_bool_var(f"{p}_root_{i}")
            model.add(initial==1-types[i][0]-sum(seen[i]))
            model.add(owners[i]==a).only_enforce_if(initial)
            roots[a].append(initial)
            for s in range(3):
                local = types[i][s+1]
                model.add_implication(initial,roles[a][s]).only_enforce_if(local)
                label,unused = extract(times[i+1][s],extended,model,f"{p}_tail_{i}_{s}")
                model.add(label==tails[a]).only_enforce_if((initial,local,~unused))
        traces[p] = types,arcs,owners
    for a,options in enumerate(roots):
        if options:
            model.add_max_equality(used[a],options)
        else:
            model.add(used[a]==0)
    for left,right in itertools.combinations(bodies,2):
        xs,_,owners_x = traces[left]
        ys,_,owners_y = traces[right]
        for i,(a,b) in enumerate(zip(bodies[left],bodies[right])):
            if a!=b:
                break
            for l,r in zip(xs[i],ys[i],strict=True):
                model.add(l==r)
            model.add(owners_x[i]==owners_y[i]).only_enforce_if(~xs[i][0])
    outcome,sat = solver(model,tag,15 if known else 60,1 if known else 16)
    if outcome["status"] in ("OPTIMAL","FEASIBLE"):
        initial = [sat.value(x) for x in special]
        recipe = [0]
        codes = {}
        for i,lit in enumerate(used):
            if not sat.value(lit):
                continue
            codes[i] = len(recipe)
            slot, = (s for s,x in enumerate(roles[i]) if sat.value(x))
            recipe.append(slot)
            initial.extend((i,sat.value(tails[i])))
        for s,c in enumerate(capacities):
            recipe.extend([s]*(c-recipe[1:].count(s)))
        initial.extend(sorted(set(range(83))-set(initial)))
        assert sorted(initial)==list(range(83)) and len(recipe)==41
        words = {}
        for p,body in bodies.items():
            kinds,arcs,owners = traces[p]
            local = actualize(body,kinds,arcs,sat,None)
            word = [0 if not u else codes[sat.value(owners[i])] for i,u in enumerate(local["word"])]
            assert deck_word(initial,word,recipe)==body
            words[p] = word
        outcome.update(deck=initial,third=recipe,words=words)
    print(tag,outcome["status"],round(outcome["seconds"],2),outcome["branches"],flush=True)
    return outcome


def main():
    reference = HERE/"pool.json"
    w3 = read(reference)["unrestricted"]
    chart,start = w3["third"],w3["deck"]
    capacity = [chart[1:].count(s) for s in range(3)]
    rows = read(CORPUS)["full"]
    rng = random.Random(977951)
    known = {p:rng.choices(range(41),k=len(row)-3) for p,row in rows.items()}
    source = {p:deck_word(start,word,chart) for p,word in known.items()}
    actual = {p:row[3:] for p,row in rows.items()}
    stages = {}
    for mode,names in (("pair",("E1","W3")),("all",tuple(rows))):
        one = {p:source[p] for p in names}
        pin = run_case(f"shared_{mode}_pin",one,capacity,chart,{p:known[p] for p in names})
        assert "deck" in pin
        blind = run_case(f"shared_{mode}_blind",one,capacity,chart)
        outcome = dict(pin=pin,blind=blind)
        if "deck" in blind:
            outcome["eyes"] = run_case(f"shared_{mode}_eyes",{p:actual[p] for p in names},capacity,chart)
        stages[mode] = outcome
        refs = (reference,CORPUS,HERE/"POOL_SHARED_PLAN.md",HERE/"pool_shared.py")
        (HERE/"pool_shared.json").write_text(json.dumps(dict(stages=stages,source=source,words=known,
            deck=start,third=chart,hashes={p.name:sha(p) for p in refs}),separators=(",",":")),
            encoding="utf-8")
        if "deck" not in outcome.get("eyes",{}):
            break


if __name__=="__main__":
    main()
