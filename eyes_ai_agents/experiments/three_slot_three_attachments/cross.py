import json
import random

from run import CORPUS,HERE,add_panel,cp_model,deck_word,decode,fit,read,sha,solver


def bind_choice(model,value,card,name):
    missing = model.new_bool_var(name)
    model.add(value==83).only_enforce_if(missing)
    model.add(value==card).only_enforce_if(~missing)


def common(bodies,third,tag,known=None):
    m = len(third)
    model = cp_model.CpModel()
    cards = [model.new_int_var(0,82,f"initial_{s}") for s in range(2*m+1)]
    tails = [model.new_int_var_from_domain(cp_model.Domain.from_intervals([[0,82],[83+a,83+a]]),
                 f"tail_{a}") for a in range(83)]
    active = [model.new_bool_var(f"head_use_{a}") for a in range(83)]
    coded_heads = [model.new_int_var_from_domain(cp_model.Domain.from_values([a,166+a]),f"head_{a}")
                   for a in range(83)]
    root_gates = [[] for _ in range(83)]
    subsets = {}
    for p,body in bodies.items():
        panel = add_panel(model,body,third,p+"_",None if known is None else known[p])
        subsets[p] = panel
        for s in range(len(cards)):
            v = model.new_int_var(0,83,f"{p}_first_{s}")
            model.add_element(panel["state"][0][s],body+[83],v)
            bind_choice(model,v,cards[s],f"{p}_unused_{s}")
        for i,h in enumerate(body):
            root = model.new_bool_var(f"{p}_root_{i}")
            model.add(root==panel["types"][i][m]-sum(panel["incoming"][i]))
            root_gates[h].append(root)
            v = model.new_int_var(0,83,f"{p}_endcard_{i}")
            model.add_element(panel["state"][i+1][0],body+[83],v)
            unused = model.new_bool_var(f"{p}_root_unused_{i}")
            model.add(v==83).only_enforce_if(unused)
            model.add(v!=83).only_enforce_if(~unused)
            model.add(v==tails[h]).only_enforce_if([root,~unused])
    for a,label in enumerate(coded_heads):
        model.add_max_equality(active[a],root_gates[a]) if root_gates[a] else model.add(active[a]==0)
        model.add(label==a).only_enforce_if(active[a])
        model.add(label==166+a).only_enforce_if(~active[a])
        model.add(tails[a]<=82).only_enforce_if(active[a])
        model.add(tails[a]==83+a).only_enforce_if(~active[a])
    model.add(sum(active)<=41-m)
    model.add_all_different([*cards,*tails,*coded_heads])
    result,sat = solver(model,tag,10 if known else 45,1 if known else 16)
    if result["status"] in ("OPTIMAL","FEASIBLE"):
        initial = [sat.value(x) for x in cards]
        generic = {}
        for a,l in enumerate(active):
            if sat.value(l):
                generic[a] = m+len(generic)
                initial.extend([a,sat.value(tails[a])])
        initial.extend(sorted(set(range(83))-set(initial)))
        assert sorted(initial)==list(range(83))
        words = {}
        for p,body in bodies.items():
            local = decode(body,third,subsets[p],sat)["word"]
            word = []
            binding = {}
            for i,u in enumerate(local):
                if u<m:
                    word.append(u)
                else:
                    mapped = binding.setdefault(u,generic[body[i]]) if u not in binding else binding[u]
                    word.append(mapped)
            assert deck_word(initial,word,third+[0]*(41-m))==body
            words[p] = word
        result.update(deck=initial,words=words)
    print(tag,result["status"],round(result["seconds"],2),flush=True)
    return result


def main():
    prior = HERE/"result.json"
    original = read(prior)
    assert len(original["cases"])==original["catalogue"]
    rows = read(CORPUS)["full"]
    bodies = {p:r[3:] for p,r in rows.items()}
    records = []
    for i,case in enumerate(original["cases"]):
        if "word" not in case.get("w3",{}):
            continue
        name,third = case["name"],case["third"]
        by_panel = {"W3":case["w3"]}
        for p,body in bodies.items():
            if p=="W3":
                continue
            by_panel[p] = fit(name+"_panel_"+p,body,third)
            if "word" not in by_panel[p]:
                break
        entry = dict(name=name,panels=by_panel)
        if len(by_panel)==9 and all("word" in r for r in by_panel.values()):
            key = case["control"]["deck"]
            rng = random.Random(977900+i)
            words = {p:(case["control"]["word"] if p=="W3" else rng.choices(range(41),k=len(body)))
                     for p,body in bodies.items()}
            source = {p:deck_word(key,word,third+[0]*(41-len(third))) for p,word in words.items()}
            pinned = common(source,third,name+"_shared_pin",words)
            assert "deck" in pinned
            control = common(source,third,name+"_shared_control")
            entry.update(source=source,source_words=words,source_deck=key,
                         pinned=pinned,control=control)
            if "deck" in control:
                entry["shared"] = common(bodies,third,name+"_shared_eyes")
        records.append(entry)
        refs = (prior,CORPUS,HERE/"SHARED_PLAN.md",HERE/"cross.py")
        (HERE/"cross.json").write_text(json.dumps(dict(cases=records,hashes={p.name:sha(p) for p in refs}),
                                           separators=(",",":")),encoding="utf-8")
    if not records:
        (HERE/"cross.json").write_text(json.dumps(dict(cases=[],hashes={"result.json":sha(prior)})),
                                      encoding="utf-8")


if __name__=="__main__":
    main()
