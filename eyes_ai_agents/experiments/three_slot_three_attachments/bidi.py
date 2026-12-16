import json

from run import CORPUS,HERE,add_panel,catalogue,cp_model,decode,plant,read,repeats,sha,solver


def reverse_chart(third):
    return [z+(1 if z%2 else -1) if z else 0 for z in third]


def coupled(name,body,third,known=None):
    model = cp_model.CpModel()
    other = reverse_chart(third)
    m,n = len(third),len(body)
    a = add_panel(model,body,third,"direct_",known)
    b = add_panel(model,body[::-1],other,"reverse_",None if known is None else known[::-1])
    for i in range(n):
        back = n-1-i
        for u in range(m+1):
            model.add(a["types"][i][u]==b["types"][back][u])
        for j,arc in a["outgoing"][i].items():
            if j<n:
                model.add(arc==b["outgoing"][n-1-j].get(back,0))
        for j,arc in b["outgoing"][back].items():
            if j<n:
                model.add(arc==a["outgoing"][n-1-j].get(i,0))
        model.add(a["outgoing"][i].get(n,0)==b["types"][back][m]-sum(b["incoming"][back]))
        model.add(b["outgoing"][back].get(n,0)==a["types"][i][m]-sum(a["incoming"][i]))
    outcome,sat = solver(model,name,10 if known is not None else 24,1 if known is not None else 8)
    if outcome["status"] in ("OPTIMAL","FEASIBLE"):
        outcome.update(decode(body,third,a,sat))
        reverse = decode(body[::-1],other,b,sat)
        links,backlinks = {},{}
        for u,v in zip(outcome["word"],reversed(reverse["word"]),strict=True):
            if u<m:
                assert u==v
            else:
                assert v>=m
                assert links.setdefault(u,v)==v and backlinks.setdefault(v,u)==u
        outcome["reverse"] = reverse
    print(name,outcome["status"],round(outcome["seconds"],2),outcome["branches"],flush=True)
    return outcome


def main():
    body = read(CORPUS)["full"]["W3"][3:]
    sites = repeats(body)
    observed = []
    for i,(name,third) in enumerate(catalogue()):
        if not name.startswith("star_"):
            continue
        control = plant(len(body),third,sites,977000+i)
        positive = coupled(name+"_bidi_pin",control["body"],third,control["word"])
        assert "word" in positive
        blind = coupled(name+"_bidi_blind",control["body"],third)
        record = dict(name=name,third=third,control=control,positive=positive,blind=blind)
        if "word" in blind:
            record["w3"] = coupled(name+"_bidi_w3",body,third)
        observed.append(record)
        refs = (CORPUS,HERE/"BIDI_PLAN.md",HERE/"run.py",HERE/"bidi.py")
        (HERE/"bidi.json").write_text(json.dumps(dict(cases=observed,
            hashes={p.name:sha(p) for p in refs}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
