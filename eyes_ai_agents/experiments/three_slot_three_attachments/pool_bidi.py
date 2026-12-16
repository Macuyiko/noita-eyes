import json
from unittest.mock import patch

import pool
from pool import actualize
from run import CORPUS,HERE,cp_model,deck_word,digest,read,sha,solver


def reverse_slot(slot):
    return 3-slot if slot else 0


def reverse_kind(kind):
    return 5-kind if kind>=2 else kind


def anchored_chart(recovered,capacity):
    initial = recovered["third"]
    used = sorted(set(recovered["word"])-{0})
    chart = [0]+[initial[u] for u in used]
    for slot,cap in enumerate(capacity):
        remaining = cap-chart[1:].count(slot)
        assert remaining>=0
        chart.extend([slot]*remaining)
    assert len(chart)==41
    recovered["third"] = chart
    recovered["key_sha256"] = digest(recovered["deck"]+chart)
    return recovered


def test(name,body,capacity,known=None):
    model = cp_model.CpModel()
    n = len(body)
    reverse_capacity = [capacity[reverse_slot(s)] for s in range(3)]
    mirrored = None
    if known:
        word,third,parent = known
        mirrored = (word[::-1],[reverse_slot(s) for s in third],parent)
    with patch.object(pool.cp_model,"CpModel",return_value=model):
        _,types_a,arcs_a = pool.build(body,known=known)
        _,types_b,arcs_b = pool.build(body[::-1],known=mirrored)
    for records,counts in ((arcs_a,capacity),(arcs_b,reverse_capacity)):
        for slot,cap in enumerate(counts):
            model.add(sum(row[n,slot+1] for row in records if (n,slot+1) in row)<=cap)
    paths_a = [[[] for _ in range(4)] for _ in body]
    paths_b = [[[] for _ in range(4)] for _ in body]
    for arcs,paths in ((arcs_a,paths_a),(arcs_b,paths_b)):
        for entry in arcs:
            for (j,k),lit in entry.items():
                if j<n:
                    paths[j][k].append(lit)
    for i in range(n):
        j = n-1-i
        for u in range(4):
            model.add(types_a[i][u]==types_b[j][reverse_kind(u)])
        for (dest,k),lit in arcs_a[i].items():
            if dest<n:
                model.add(lit==arcs_b[n-1-dest].get((j,reverse_kind(k)),0))
        for (dest,k),lit in arcs_b[j].items():
            if dest<n:
                model.add(lit==arcs_a[n-1-dest].get((i,reverse_kind(k)),0))
        for u in (1,2,3):
            v = reverse_kind(u)
            model.add(arcs_a[i].get((n,u),0)==types_b[j][v]-sum(paths_b[j][v]))
            model.add(arcs_b[j].get((n,v),0)==types_a[i][u]-sum(paths_a[i][u]))
    result,sat = solver(model,name,10 if known else 40,1 if known else 16)
    if result["status"] in ("OPTIMAL","FEASIBLE"):
        x = anchored_chart(actualize(body,types_a,arcs_a,sat,None),capacity)
        y = anchored_chart(actualize(body[::-1],types_b,arcs_b,sat,None),reverse_capacity)
        forward,reverse = {},{}
        for a,b in zip(x["word"],reversed(y["word"]),strict=True):
            assert (a==0)==(b==0)
            assert reverse_slot(x["third"][a])==y["third"][b]
            assert forward.setdefault(a,b)==b and reverse.setdefault(b,a)==a
        assert deck_word(x["deck"],x["word"],x["third"])==body
        assert deck_word(y["deck"],y["word"],y["third"])==body[::-1]
        result.update(x)
        result["reverse"] = y
    print(name,result["status"],round(result["seconds"],2),flush=True)
    return result


def main():
    saved = HERE/"pool_cross.json"
    before = read(saved)
    source = before["source"]
    capacity = before["capacities"]
    pinned = test("pool_bidi_pin",source["body"],capacity,(source["word"],source["third"],0))
    assert "word" in pinned
    blind = test("pool_bidi_blind",source["body"],capacity)
    outcome = dict(pinned=pinned,blind=blind,capacities=capacity,cases={})
    if "word" in blind:
        rows = read(CORPUS)["full"]
        for name,row in rows.items():
            if name=="W3":
                continue
            outcome["cases"][name] = test("pool_bidi_"+name,row[3:],capacity)
    refs = (saved,CORPUS,HERE/"POOL_BIDI_PLAN.md",HERE/"pool_bidi.py",HERE/"pool.py")
    outcome["hashes"] = {p.name:sha(p) for p in refs}
    (HERE/"pool_bidi.json").write_text(json.dumps(outcome,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
