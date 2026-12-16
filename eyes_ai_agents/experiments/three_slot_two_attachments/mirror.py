import json

from run import CORPUS,HERE,add_panel,cp_model,deck_word,decode,read,sha,solver


def reflect(u):
    return u^2 if u<4 else u


def couple(body,third,name,known=None):
    assert third==[3,0,8,0]
    model = cp_model.CpModel()
    n = len(body)
    mirror = body[::-1]
    m = len(third)
    a = add_panel(model,body,third,"forward_",known)
    mirrored = [reflect(u) for u in reversed(known)] if known else None
    b = add_panel(model,mirror,third,"reverse_",mirrored)
    for i in range(n):
        j = n-1-i
        for u in range(m+1):
            model.add(a["types"][i][u]==b["types"][j][reflect(u)])
        for t,flag in a["outgoing"][i].items():
            if t==n:
                continue
            required = b["outgoing"][n-1-t].get(j,0)
            model.add(flag==required)
        for t,flag in b["outgoing"][j].items():
            if t==n:
                continue
            required = a["outgoing"][n-1-t].get(i,0)
            model.add(flag==required)
        model.add(a["outgoing"][i].get(n,0)==
                  b["types"][j][m]-sum(b["incoming"][j]))
        model.add(b["outgoing"][j].get(n,0)==
                  a["types"][i][m]-sum(a["incoming"][i]))
    result,sat = solver(model,name,10 if known else 60,1 if known else 16)
    if result["status"] in ("OPTIMAL","FEASIBLE"):
        x,y = decode(body,third,a,sat),decode(mirror,third,b,sat)
        binding = {}
        inverse = {}
        for u,v in zip(x["word"],reversed(y["word"]),strict=True):
            if u<4:
                assert reflect(u)==v
            else:
                assert v>=4
                assert binding.setdefault(u,v)==v and inverse.setdefault(v,u)==u
        assert deck_word(x["deck"],x["word"],third+[0]*37)==body
        assert deck_word(y["deck"],y["word"],third+[0]*37)==mirror
        result.update(forward=x,backward=y,binding=binding)
    print(name,result["status"],result["branches"],round(result["solver_time"],2),flush=True)
    return result


def main():
    prior = HERE/"result.json"
    old, = (case for case in read(prior)["cases"] if case["name"]=="disjoint_HT")
    assert old["eyes"]["status"]=="UNKNOWN"
    plant = old["source"]
    third = old["third"]
    pinned = couple(plant["body"],third,"mirror_pinned",plant["word"])
    assert "forward" in pinned
    blind = couple(plant["body"],third,"mirror_blind")
    result = dict(pinned=pinned,blind=blind)
    if "forward" in blind:
        body = read(CORPUS)["full"]["W3"][3:]
        result["eyes"] = couple(body,third,"mirror_eyes")
    refs = (prior,CORPUS,HERE/"MIRROR_PLAN.md",HERE/"mirror.py")
    result["hashes"] = {p.name:sha(p) for p in refs}
    (HERE/"mirror.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
