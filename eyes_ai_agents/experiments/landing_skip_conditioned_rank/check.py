import hashlib
import itertools
import json
import runpy
import subprocess
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent/"landing_skip_hidden_modes"
old = runpy.run_path(str(PREV/"check.py"))
read,sha = old["read"],old["sha"]


def row(a,b,c,d):
    value = Counter([a,d])
    value.subtract([b,c])
    return value


def verify(rows,ties,windows,ans,index,ctx,prior,conditional,source):
    n,flags,mode_ids,relative,base,bank,block = ctx
    mode_id = {tuple(w):i for i,w in enumerate(flags)}
    m = len(ties)
    selected_case = ans["which"]
    states = {}
    for g,window in enumerate(windows):
        a,b = window["cells"]
        left,right = rows[a[0]][a[1]:a[2]],rows[b[0]][b[1]:b[2]]
        for i,((x0,x1),(y0,y1)) in enumerate(zip(itertools.pairwise(left),itertools.pairwise(right),strict=True)):
            states[g,i] = row(x0,x1,y0,y1)
    imposed = [r for (g,j),r in states.items() if g==selected_case]
    end = m+len(imposed)
    assert len(imposed)==ans["fixed_rows"] and len(states)-len(imposed)==ans["checked_state_forms"]
    pairs = [tuple(tuple(rows[p][t-2:t+1]) for p,t in e["cells"]) for e in ties]
    breakdown = Counter()
    learned = []
    for q in ans["new"]:
        modes = q["selected"]
        on = set(modes)
        proof = q["certificate"]
        actual = Counter()
        local = []
        for i,w in proof["weights"]:
            if i<m:
                component = Counter()
                for word,v in zip(pairs[i],(1,-1),strict=True):
                    a,_,c = word
                    v *= 42 if mode_id.get(word) in on else 1
                    component[c] += v
                    component[a] -= v
                local.append([i,w])
            elif i<end:
                component = imposed[i-m]
            else:
                a,b,c = flags[modes[i-end]]
                component = {a:1,b:-2,c:1}
                local.append([m+i-end,w])
            for label,value in component.items():
                actual[label] += value*w
        target = tuple(proof["target"])
        if proof["kind"]=="state":
            assert target[0]!=selected_case
            expected = states[target]
        else:
            a,b = target
            assert proof["kind"]=="pair" and a!=b
            expected = {a:1,b:-1}
        reduce = lambda x:{k:v%83 for k,v in x.items() if v%83}
        assert reduce(actual)==reduce(expected)
        clause = block(modes,dict(weights=local))
        assert tuple(q["clause"])==clause
        assert clause not in bank and clause not in prior and clause not in conditional and clause not in learned
        learned.append(clause)
        breakdown[proof["kind"]] += 1
    top = n+2*m
    extra = []
    for i,(a,b) in enumerate(mode_ids):
        if ties[i]["policy"]==selected_case:
            extra.extend((-v,) for v in relative[i])
        elif a and b:
            extra.append(tuple(sorted({-a,-b})))
    drift = read(HERE.parent/"landing_skip_isomorph_controls/drift.json")["cases"][index]
    for entry in drift["obligations"]:
        if entry["window"]!=selected_case:
            extra.extend(tuple(v for i in path for v in relative[i]) for path in entry["chains"])
    for entry in read(HERE.parent/"landing_skip_short_returns/result.json")["cases"][index]["entries"]:
        allowed = entry["cases"][int(entry["window"]==selected_case)]["accepted"]
        trial = []
        for mask in allowed:
            top += 1
            trial.append(top)
            extra.extend((-top,(i+1)*(1 if i in mask["on"] else -1)) for i in entry["flags"])
        extra.append(tuple(trial))
    assert list(map(list,extra))==ans["extra"]
    cap = ans["cap"]
    nv,limit = old["counter"](n,cap)
    shift = top-n
    limit = [tuple((v+shift if v>0 else v-shift) if abs(v)>n else v for v in c) for c in limit]
    clauses = base+extra+sorted(bank|set(prior)|set(conditional))+limit
    assert len(clauses)==ans["initial_clauses"]
    status = ans["status"]
    checked = dict(cap=cap,which=selected_case,status=status,new=dict(breakdown))
    if status=="VERIFIED_UNSAT":
        assert not ans["completions"]
        for filename,digest in ans["verify"]["hashes"].items():
            assert sha(HERE/filename)==digest
        head = "cap"+ans["filename"]
        formula,proof = HERE/(head+".cnf"),HERE/(head+".drat")
        header,*raw = formula.read_text(encoding="ascii").splitlines()
        rows_ = [tuple(map(int,r.split())) for r in raw]
        assert header==f"p cnf {nv+shift} {len(clauses)+len(learned)}"
        assert rows_==[c+(0,) for c in clauses+learned]
        checker = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
        independent = subprocess.run([str(checker),str(formula),str(proof)],check=True,timeout=60,capture_output=True)
        assert b"s VERIFIED" in independent.stdout
    elif status=="FULL_REPLAY":
        decision = ans["completions"][-1]
        w = decision["value"]
        produced,choices = old["physical"]["decode"](rows,ties,w["ring"],w["book"])
        assert hashlib.sha256(bytes(produced.values())).hexdigest()==w["code_hash"]
        assert [i for i,word in enumerate(flags) if choices[tuple(word)]]==decision["selected"]
        q = [w["ring"].index(x) for x in range(83)]
        assert all(bool(sum(q[x]*v for x,v in z.items())%83)==(g!=selected_case)
                   for (g,i),z in states.items())
        if source is not None:
            ring,book,_ = old["physical"]["anchored"](source)
            assert ring==w["ring"] and book==w["book"]
        checked["verified_emissions"] = len(produced)
    return checked


def main():
    path = HERE/"result.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha(ROOT/rel)==digest
    corpus = read(ROOT/"data/corpus.json")["full"]
    source = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    rows = [s["rows"] for s in source]+[corpus]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    windows = [c["windows"] for c in read(HERE.parent/"landing_skip_translation_states/result.json")["cases"]]
    context = [old["context"](r,ties,i) for i,r in enumerate(rows)]
    controls = [verify(rows[i],ties,windows[i],result["controls"][i],i,context[i],[],[],source[i])
                for i in range(2)]
    assert bool(result["target"])==all(x["status"]=="FULL_REPLAY" for x in controls)
    start = read(PREV/"result.json")
    shared = [tuple(c["clause"]) for group in start["target"] for result_ in group for c in result_["fresh"]]
    partial = {i:[] for i in (-1,0,1,2)}
    target = []
    for group in result["target"]:
        assert [b["which"] for b in group]==[-1,0,1,2]
        details = []
        for item in group:
            i = item["which"]
            details.append(verify(corpus,ties,windows[2],item,2,context[2],shared,partial[i],None))
            partial[i].extend(tuple(p["clause"]) for p in item["new"])
        target.append(details)
    outcome = dict(status="PASS",result_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()),
                   controls=controls,target=target)
    (HERE/"audit.json").write_text(json.dumps(outcome,indent=2)+"\n",encoding="ascii")
    print(outcome)


if __name__=="__main__":
    main()
