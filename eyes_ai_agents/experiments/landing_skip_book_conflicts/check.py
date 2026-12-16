import hashlib
import itertools
import json
import runpy
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COND = HERE.parent/"landing_skip_conditioned_rank"
prior = runpy.run_path(str(COND/"check.py"))
old = prior["old"]
read = prior["read"]


def sha(path):
    with path.open("rb") as h:
        return hashlib.file_digest(h,"sha256").hexdigest()


def verify(rows,ties,windows,response,index,context,library,conditional,source):
    n,m = context[0],len(ties)
    modes,relative,base,bank,block = context[1],context[3],context[4],context[5],context[6]
    allowed = {tuple(w):i for i,w in enumerate(modes)}
    translated = response["which"]
    outer = defaultdict(set)
    words = set()
    for seq in rows.values():
        for a,b,c in zip(seq[1:],seq[2:],seq[3:]):
            outer[a,c].add(b)
            words.add((a,b,c))
    states = {}
    for g,window in enumerate(windows):
        (p,a,b),(q,c,d) = window["cells"]
        for i,((x,y),(u,v)) in enumerate(zip(itertools.pairwise(rows[p][a:b]),
                itertools.pairwise(rows[q][c:d]),strict=True)):
            states[g,i] = prior["row"](x,y,u,v)
    imposed = [r for (g,_),r in states.items() if g==translated]
    assert len(imposed)==response["fixed_rows"] and len(states)-len(imposed)==response["checked_state_forms"]
    end = m+len(imposed)
    pairs = [tuple(tuple(rows[p][t-2:t+1]) for p,t in e["cells"]) for e in ties]

    def input_row(word,on):
        a,b,c = word
        assert a!=c
        coef = 42 if allowed.get(word) in on else 1
        return {a:-coef,c:coef}

    fresh = []
    kinds = Counter()
    for proof in response["new"]:
        selection = proof["selected"]
        chosen = set(selection)
        co = Counter()
        retained = []
        c = proof["certificate"]
        for i,w in c["weights"]:
            if i<m:
                a,b = pairs[i]
                left = Counter(input_row(a,chosen) if a[0]!=a[2] else {})
                left.subtract(input_row(b,chosen) if b[0]!=b[2] else {})
                row = left
                retained.append([i,w])
            elif i<end:
                row = imposed[i-m]
            else:
                a,b,d = modes[selection[i-end]]
                row = {a:1,b:-2,d:1}
                retained.append([m+i-end,w])
            for k,val in row.items():
                co[k] += val*w
        mode_premises = set()
        if c["kind"]=="state":
            assert c["target"][0]!=translated
            expected = states[tuple(c["target"])]
        elif c["kind"]=="pair":
            a,b = c["target"]
            assert a!=b
            expected = {a:1,b:-1}
        else:
            assert c["kind"]=="book"
            a,b = map(tuple,c["target"])
            for trip in (a,b):
                assert trip in words and trip[0]!=trip[2]
                if trip in allowed:
                    j = allowed[trip]
                    mode_premises.add(-j-1 if j in chosen else j+1)
                else:
                    assert len(outer[trip[0],trip[2]])>=2
            expected = Counter(input_row(a,chosen))
            expected.subtract({k:2*v for k,v in input_row(b,chosen).items()})
        canon = lambda v:{k:x%83 for k,x in v.items() if x%83}
        assert canon(co)==canon(expected)
        clause = tuple(sorted(set(block(selection,dict(weights=retained)))|mode_premises,key=abs))
        assert clause==tuple(proof["clause"])
        assert clause not in bank and clause not in library and clause not in conditional and clause not in fresh
        fresh.append(clause)
        kinds[c["kind"]] += 1
    top = n+2*m
    extras = []
    for i,(a,b) in enumerate(context[2]):
        if ties[i]["policy"]==translated:
            extras.extend((-v,) for v in relative[i])
        elif a and b:
            extras.append(tuple(sorted({-a,-b})))
    d = read(HERE.parent/"landing_skip_isomorph_controls/drift.json")["cases"][index]
    for o in d["obligations"]:
        if o["window"]!=translated:
            extras.extend(tuple(v for i in path for v in relative[i]) for path in o["chains"])
    short = read(HERE.parent/"landing_skip_short_returns/result.json")["cases"][index]
    for table in short["entries"]:
        selectors = []
        for chosen in table["cases"][int(table["window"]==translated)]["accepted"]:
            top += 1
            selectors.append(top)
            extras.extend((-top,(i+1)*(1 if i in chosen["on"] else -1)) for i in table["flags"])
        extras.append(tuple(selectors))
    assert list(map(list,extras))==response["extra"]
    cap = response["cap"]
    nv,limit = old["counter"](n,cap)
    shift = top-n
    limit = [tuple(v+(shift if v>0 else -shift) if abs(v)>n else v for v in c) for c in limit]
    clauses = base+extras+sorted(bank|set(library)|set(conditional))+limit
    assert len(clauses)==response["initial_clauses"]
    out = dict(which=translated,cap=cap,status=response["status"],certificates=dict(kinds))
    if response["status"]=="VERIFIED_UNSAT":
        proof = response["verify"]
        assert proof["verified"] and not response["completions"]
        assert proof["binary"]["counts"]==proof["comparison"]["counts"]
        for f,digest in proof["hashes"].items():
            assert sha(HERE/f)==digest
        base = HERE/response["name"]
        dimacs = base.with_suffix(".cnf")
        head,*data = dimacs.read_text(encoding="ascii").splitlines()
        assert head==f"p cnf {nv+shift} {len(clauses)+len(fresh)}"
        assert [tuple(map(int,s.split())) for s in data]==[r+(0,) for r in clauses+fresh]
        assert b"s VERIFIED" in base.with_suffix(".log").read_bytes()
        receipt = proof["check"]
        assert not receipt["guard"] and receipt["exitcode"]==0 and receipt["status"]=="VERIFIED_UNSAT"
        assert receipt["command"]==[str(HERE.parent/"landing_skip_binary_proof/drat-trim-binary.exe"),
            str(dimacs),str(base.with_suffix(".bin")),"-i","-U","-w","-t","240"]
    elif response["status"]=="FULL_REPLAY":
        last = response["completions"][-1]
        value = last["value"]
        ring,book = value["ring"],value["book"]
        plain,used = old["physical"]["decode"](rows,ties,ring,book)
        assert ring[:2]==[17,36] and last["selected"]==[i for i,w in enumerate(modes) if used[tuple(w)]]
        assert value["code_hash"]==hashlib.sha256(bytes(plain.values())).hexdigest()
        assert all(bool(sum(ring.index(x)*v for x,v in r.items())%83)==(g!=translated)
                   for (g,_),r in states.items())
        if source:
            known,code,_ = old["physical"]["anchored"](source)
            assert ring==known and book==code
        out["replay_cells"] = len(plain)
    return out


def main():
    path = HERE/"result.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha(ROOT/rel)==digest
    plants = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    corpus = read(ROOT/"data/corpus.json")["full"]
    rows = [s["rows"] for s in plants]+[corpus]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    shape = read(HERE.parent/"landing_skip_translation_states/result.json")["cases"]
    context = [old["context"](r,ties,i) for i,r in enumerate(rows)]
    controls = [verify(rows[i],ties,shape[i]["windows"],a,i,context[i],[],[],plants[i])
                for i,a in enumerate(result["controls"])]
    assert bool(result["target"])==all(c["status"]=="FULL_REPLAY" for c in controls)
    earlier = read(HERE.parent/"landing_skip_hidden_modes/result.json")["target"]
    lib = [tuple(p["clause"]) for cap in earlier for group in cap for p in group["fresh"]]
    bank = {r["which"]:[tuple(c["clause"]) for c in r["new"]] for r in read(COND/"result.json")["target"][0]}
    bank[0].extend(tuple(c["clause"]) for c in read(COND/"h1.json")["outcome"]["new"])
    bank[0].extend(map(tuple,read(COND/"chords_audit.json")["H1_new"]))
    bank[1].extend((v,) for v in read(HERE.parent/"landing_skip_anchor_displacements/audit.json")["target"][1]["new_units"])
    target = []
    for cap in result["target"]:
        assert [a["which"] for a in cap]==[-1,0,1]
        target.append([verify(corpus,ties,shape[-1]["windows"],a,2,context[-1],lib,bank[a["which"]],None) for a in cap])
        for a in cap:
            bank[a["which"]].extend(tuple(p["clause"]) for p in a["new"])
    checked = dict(status="PASS",result_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()),
                   controls=controls,target=target)
    (HERE/"audit.json").write_text(json.dumps(checked,indent=2)+"\n",encoding="ascii")
    print(checked)


if __name__=="__main__":
    main()
