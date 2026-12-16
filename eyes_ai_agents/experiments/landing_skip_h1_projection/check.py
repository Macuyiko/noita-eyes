import hashlib
import itertools
import json
import runpy
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COND = HERE.parent/"landing_skip_conditioned_rank"
PREV = HERE.parent/"landing_skip_book_conflicts"
context = runpy.run_path(str(HERE.parent/"landing_skip_hidden_modes/check.py"))
read,sha = context["read"],context["sha"]


def extra_clauses(flags,relative,loc,table,obs):
    extra = []
    for j,(a,b) in enumerate(flags):
        if loc[j]["policy"]==0:
            extra.extend((-v,) for v in relative[j])
        elif a and b:
            extra.append(tuple(sorted({-a,-b})))
    for item in obs:
        if item["window"]!=0:
            extra.extend(tuple(q for i in row for q in relative[i]) for row in item["chains"])
    top = relative[-1][-1]
    for t in table:
        selectors = []
        for case in t["cases"][int(t["window"]==0)]["accepted"]:
            top += 1
            selectors.append(top)
            extra.extend((-top,(i+1)*(1 if i in case["on"] else -1)) for i in t["flags"])
        extra.append(tuple(selectors))
    return extra,top


def force_rows(rows,loc,windows,choices,proof,known_if,omitted):
    ids = {tuple(w):i for i,w in enumerate(choices)}
    pairs = [tuple(tuple(rows[p][t-2:t+1]) for p,t in e["cells"]) for e in loc]
    states = {}
    for w in windows:
        a,b = w["cells"]
        r,s = rows[a[0]][a[1]:a[2]],rows[b[0]][b[1]:b[2]]
        for i,((x,y),(u,v)) in enumerate(zip(itertools.pairwise(r),itertools.pairwise(s),strict=True)):
            z = Counter([x,v])
            z.subtract([y,u])
            states[w["policy"],i] = z
    translation = [r for (g,i),r in states.items() if g==0]
    m = len(pairs)
    end = m+len(translation)
    on = set(proof["selected"])
    assert not any(i+1 in omitted for i in on)
    assert len(on)==len(proof["selected"])<=11
    applied,retained = Counter(),[]
    for r,v in proof["certificate"]["weights"]:
        if r<m:
            coeff = Counter()
            for (a,b,c),sign in zip(pairs[r],(1,-1),strict=True):
                factor = 42 if ids.get((a,b,c)) in on else 1
                coeff[a] -= sign*factor
                coeff[c] += sign*factor
            retained.append([r,v])
        elif r<end:
            coeff = translation[r-m]
        else:
            a,b,c = choices[proof["selected"][r-end]]
            coeff = {a:1,b:-2,c:1}
            retained.append([m+r-end,v])
        for x,b in coeff.items():
            applied[x] += b*v
    kind = proof["certificate"]["kind"]
    a,b = proof["certificate"]["target"]
    if kind=="pair":
        assert a!=b
        forbidden = {a:1,b:-1}
    else:
        assert kind=="state" and a!=0
        forbidden = states[a,b]
    canonical = lambda line:{k:v%83 for k,v in line.items() if v%83}
    assert canonical(applied)==canonical(forbidden)
    return known_if(proof["selected"],dict(weights=retained))


def main():
    path = HERE/"result.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha(ROOT/rel)==digest
    rows = read(ROOT/"data/corpus.json")["full"]
    loc = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    n,available,flags,relative,base,bank,known_if = context["context"](rows,loc,2)
    windows = read(HERE.parent/"landing_skip_translation_states/result.json")["cases"][-1]["windows"]
    short = read(HERE.parent/"landing_skip_short_returns/result.json")["cases"][-1]["entries"]
    obs = read(HERE.parent/"landing_skip_isomorph_controls/drift.json")["cases"][-1]["obligations"]
    protected = {a for e,p in zip(loc,flags,strict=True) if e["policy"]==0 for a in p if a}
    retained = {a for e,p in zip(loc,flags,strict=True) if e["policy"]!=0 for a in p if a}
    assert sorted(protected)==result["omitted"] and sorted(retained)==result["retained"]
    assert len(retained)==90 and len(protected)==51 and not protected&retained
    extras,top = extra_clauses(flags,relative,loc,short,obs)
    earlier = read(HERE.parent/"landing_skip_hidden_modes/result.json")["target"]
    bank.update(tuple(s["clause"]) for cap in earlier for branch in cap for s in branch["fresh"])
    bank.update(tuple(s["clause"]) for s in read(COND/"result.json")["target"][0][1]["new"])
    bank.update(tuple(s["clause"]) for s in read(COND/"h1.json")["outcome"]["new"])
    bank.update(map(tuple,read(COND/"chords_audit.json")["H1_new"]))
    last = read(PREV/"result.json")["target"][0][1]["new"]
    bank.update(tuple(p["clause"]) for p in last)
    transcript = Counter(x+1 for p in last for x in p["selected"])
    decision = min(retained,key=lambda v:(abs(len(last)-2*transcript[v]),v))
    assert (decision,transcript[decision],len(last))==(result["chosen"],result["transcript_count"],result["total_transcript"])
    whole = base+extras+sorted(bank)
    projected = [c for c in whole if not {abs(v) for v in c}&protected]
    assert (len(whole),len(projected))==(result["old"],result["base"])
    vars1,cap = context["counter"](len(retained),11)
    ordered = sorted(retained)
    def lift(v):
        pos = abs(v)
        var = ordered[pos-1] if pos<=len(ordered) else top+pos-len(ordered)
        return var if v>0 else -var
    capacity = [tuple(lift(v) for v in cl) for cl in cap]
    answers = []
    for polarity,item in zip((-1,1),result["branches"],strict=True):
        assert item["polarity"]==polarity
        formula = projected+capacity+[(polarity*decision,)]
        assert item["initial"]==len(formula)
        for p in item["proofs"]:
            clause = force_rows(rows,loc,windows,available,p,known_if,protected)
            assert list(clause)==p["clause"]
            assert not {abs(x) for x in clause}&protected
            assert clause not in formula
            formula.append(clause)
        if item["status"]=="VERIFIED_UNSAT":
            receipt = item["verify"]
            assert receipt["binary"]["counts"]==receipt["comparison"]["counts"]
            for name,digest in receipt["hashes"].items():
                assert sha(HERE/name)==digest
            stem = item["name"]
            dimacs = HERE/f"{stem}.cnf"
            header,*lines = dimacs.read_text(encoding="ascii").splitlines()
            assert header==f"p cnf {vars1+top-len(ordered)} {len(formula)}"
            assert [tuple(map(int,row.split())) for row in lines]==[c+(0,) for c in formula]
            checker = receipt["check"]
            assert not checker["guard"] and checker["exitcode"]==0
            assert b"s VERIFIED" in (HERE/f"{stem}.log").read_bytes()
            assert checker["command"]==[str(HERE.parent/"landing_skip_binary_proof/drat-trim-binary.exe"),
                str(dimacs),str(HERE/f"{stem}.bin"),"-i","-U","-w","-t","240"]
        answers.append(dict(polarity=polarity,status=item["status"],checked=len(item["proofs"])))
    audit = dict(status="PASS",retained=len(retained),omitted=len(protected),branches=answers,
                 result_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(audit)


if __name__=="__main__":
    main()
