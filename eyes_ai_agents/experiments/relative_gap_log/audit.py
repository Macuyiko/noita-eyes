"""Independent literal modular checks and exhaustive partial-chart recovery."""
import hashlib
import json
import re
from collections import Counter
from itertools import product
from pathlib import Path


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83
INVERSE={x:next(y for y in range(1,P) if x*y%P==1) for x in range(1,P)}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def observations(rows,text):
    outcomes=set()
    for r,s in zip(rows,text,strict=True):
        assert len(r)==len(s)+4
        for i,c in enumerate(s,4):
            outcomes.add((r[i-2],r[i-1],r[i],c))
    assert len(outcomes)==len({o[:3] for o in outcomes})
    return sorted(outcomes)


def code(q,a,b,c):
    numerator=(q[c]-q[b])%P
    denominator=(q[b]-q[a])%P
    return numerator*INVERSE[denominator]%P


def scan_eight(records,pin):
    remaining=set(range(P))-set(pin.values())
    hidden=sorted(set(range(P))-set(pin))
    order={raw:i for i,raw in enumerate(hidden)}
    ready=[[] for _ in range(len(hidden)+1)]
    for a,b,c,f in records:
        index=max((order.get(key,-1) for key in (a,b,c)))+1
        ready[index].append((a,b,c,f))
    charts=[]
    seen=0
    table={}
    q=dict(pin)

    def visit(level,candidates):
        nonlocal seen
        seen+=1
        inserted=[]
        for a,b,c,f in ready[level]:
            z=code(q,a,b,c)
            if z in table:
                if table[z]!=f:
                    break
            else:
                inserted.append(z)
                table[z]=f
        else:
            if not candidates:
                charts.append([q[j] for j in range(P)])
            else:
                x=hidden[level]
                for rank in sorted(candidates):
                    q[x]=rank
                    visit(level+1,candidates-{rank})
                del q[x]
        for z in inserted:
            del table[z]

    visit(0,remaining)
    return charts,seen


def main():
    artifact=(HERE/"result.json").read_bytes()
    result=json.loads(artifact)
    for file,digest in result["hashes"].items():
        assert sha((ROOT/file).read_bytes())==digest
    source=json.loads((ROOT/"experiments/chart_free_relative_source/result.json").read_bytes())
    full=json.loads((ROOT/"data/corpus.json").read_bytes())
    assert source["target"]==[full["full"][n] for n in full["names"]]
    assert sum(map(len,source["target"]))==1036
    fixture=source["plants"]["ratio"]
    rows,text=fixture["rows"],fixture["truth"]["plaintext"]
    chart=fixture["chart"]
    truth=[(x-chart[0])*INVERSE[(chart[1]-chart[0])%P]%P for x in chart]
    assert result["truth_sha256"]==sha(bytes(truth))
    assert [len(x) for x in rows]==[len(x) for x in source["target"]]
    fitted=observations(rows[:7],text[:7])
    train_gaps={tuple(sorted((a,b))) for x,y,z,_ in fitted for a,b in ((x,y),(y,z))}
    cases={}
    powers=[2**i%P for i in range(P-1)]
    logs={n:i for i,n in enumerate(powers)}
    assert len(logs)==82 and powers[41]==82
    modulo_checks=0
    for a,b,invert_a,invert_b in product(range(82),range(82),range(2),range(2)):
        first=(-1 if invert_a else 1)*powers[a]%P
        second=(-1 if invert_b else 1)*powers[b]%P
        result_log=logs[second*INVERSE[first]%P]
        expected=b-a+(41 if invert_a!=invert_b else 0)
        assert expected-result_log in (-82,0,82)
        modulo_checks+=1
    fitted_original=[[code(truth,r[i-2],r[i-1],r[i]) for i in range(4,len(r))] for r in rows]
    assert fitted_original==fixture["truth"]["codes"]
    reserve_chars=226
    for name,test in result["cases"].items():
        assert test["gaps"]==len(train_gaps) and test["observations"]==len(fitted)
        log=(HERE/f"{name}.log").read_bytes()
        assert test["log_sha256"]==sha(log)
        msg=log.decode()
        stages=re.findall(r"Starting search at ([0-9.]+)s with (\d+) workers",msg)
        assert all(n=="16" for _,n in stages)
        cases[name]=dict(search_start=stages[0][0] if stages else None,branches=test["branches"],
                         status=test["status"],wall=test["wall"])
        if "chart" not in test:
            assert test["status"]=="UNKNOWN"
            continue
        k=test["chart"]
        assert sorted(k)==list(range(P)) and k[:2]==[0,1] and sha(bytes(k))==test["chart_sha256"]
        assert all(k[i]==x for i,x in test["pins"])
        table={}
        for a,b,c,ch in fitted:
            z=code(k,a,b,c)
            assert table.setdefault(z,ch)==ch
            assert test["complete_table"][logs[z]]==ch
        assert [list(e) for e in sorted(table.items())]==test["reserve"]["codebook"]
        counter=Counter()
        for r,s in zip(rows[7:],text[7:],strict=True):
            for i,ch in enumerate(s,4):
                z=code(k,r[i-2],r[i-1],r[i])
                counter["unknown" if z not in table else "right" if table[z]==ch else "wrong"]+=1
        assert sum(counter.values())==reserve_chars
        assert [counter[n] for n in ("right","unknown","wrong")]==[
            test["reserve"][n] for n in ("correct","unseen","wrong")]
        cases[name]["verified_reserve"]=dict(counter)
    frozen=result["cases"]["eight-withheld"]
    pinned=dict(frozen["pins"])
    assert pinned=={i:truth[i] for i in range(75)}
    solutions,visits=scan_eight(fitted,pinned)
    assert solutions==[truth]==[frozen["chart"]]
    supplied=(HERE/"known-table.json").read_bytes()
    known=json.loads(supplied)
    known_log=(HERE/"known-table.log").read_bytes()
    assert known["code_sha256"]==sha((HERE/"known_table.py").read_bytes())
    assert known["prior"]==sha((ROOT/"experiments/chart_free_relative_source/result.json").read_bytes())
    assert known["log_sha256"]==sha(known_log)
    policy=fixture["truth"]["meaning"]
    domains=Counter(policy)
    count=sum(domains[f]-(policy[81]==f) for a,b,c,f in fitted if a!=c)
    assert count==known["choices"]
    assert all(policy[code(truth,a,b,c)-1]==f for a,b,c,f in fitted)
    started=re.findall(rb"Starting search at ([0-9.]+)s with 16 workers",known_log)
    cases["known-table"]=dict(search_start=started[0].decode() if started else None,
                              status=known["status"],wall=known["wall"],branches=known["branches"])
    if "chart" in known:
        q=known["chart"]
        assert sorted(q)==list(range(P)) and q[:2]==[0,1] and sha(bytes(q))==known["chart_sha256"]
        assert all(policy[code(q,a,b,c)-1]==f for a,b,c,f in fitted)
        hits=sum(policy[code(q,r[i-2],r[i-1],r[i])-1]==c for r,s in zip(rows[7:],text[7:],strict=True)
                 for i,c in enumerate(s,4))
        assert hits==known["reserved"]
        assert known["true_positions"]==sum(x==y for x,y in zip(q,truth,strict=True))
    else:
        assert known["status"]=="UNKNOWN"
    receipt=dict(status="PASS",result_sha256=sha(artifact),audit_sha256=sha(Path(__file__).read_bytes()),
                 known_table_sha256=sha(supplied),
                 modulo_checks=modulo_checks,partial_chart_solutions=len(solutions),
                 partial_chart_nodes=visits,cases=cases)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt,flush=True)


if __name__=="__main__":
    main()
