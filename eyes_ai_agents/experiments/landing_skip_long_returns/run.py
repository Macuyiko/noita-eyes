import hashlib
import itertools
import json
import runpy
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COND = HERE.parent/"landing_skip_conditioned_rank"
PROJ = HERE.parent/"landing_skip_h1_projection"
BOOK = HERE.parent/"landing_skip_book_conflicts"
WINDOWS = HERE.parent/"landing_skip_translation_states/result.json"
SHORT = HERE.parent/"landing_skip_short_returns/result.json"
CORPUS = ROOT/"data/corpus.json"
TIES = HERE.parent/"suffix_ring_all_inside/result.json"
old = runpy.run_path(str(PROJ/"check.py"))
geo = runpy.run_path(str(COND/"geometry.py"))
core = geo["CORE"]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(rows,ties,windows):
    parsed = core["OLD"]["prepare"](rows,ties)
    _,pairs,_,available,ids = parsed
    context = old["context"]["context"](rows,ties,2)
    _,_,flags,relative,base,bank,_ = context
    tables = read(SHORT)["cases"][-1]["entries"]
    obs_path = HERE.parent/"landing_skip_isomorph_controls/drift.json"
    obs = read(obs_path)["cases"][-1]["obligations"]
    added,top = old["extra_clauses"](flags,relative,ties,tables,obs)
    prior = read(HERE.parent/"landing_skip_hidden_modes/result.json")["target"]
    bank.update(tuple(p["clause"]) for cap in prior for case in cap for p in case["fresh"])
    bank.update(tuple(p["clause"]) for p in read(COND/"result.json")["target"][0][1]["new"])
    bank.update(tuple(p["clause"]) for p in read(COND/"h1.json")["outcome"]["new"])
    units = read(COND/"chords_audit.json")["H1_new"]
    bank.update(map(tuple,units))
    bank.update(tuple(p["clause"]) for p in read(BOOK/"result.json")["target"][0][1]["new"])
    previous = read(PROJ/"result.json")
    omitted = set(previous["omitted"])
    projected = [c for c in base+added+sorted(bank) if not {abs(v) for v in c}&omitted]
    assert len(projected)==previous["base"]
    prior_audit = read(PROJ/"audit.json")
    assert prior_audit["result_sha256"]==sha(PROJ/"result.json") and prior_audit["branches"][1]["status"]=="VERIFIED_UNSAT"
    decision = previous["chosen"]
    projected.extend(sorted({tuple(p["clause"]) for b in previous["branches"] for p in b["proofs"]}))
    projected.append((-decision,))
    rank_rows = [r for g,_,r in geo["state_rows"](rows,windows) if g==0]
    return dict(pairs=pairs,available=available,ids=ids,rank_rows=rank_rows,top=top,scopes=tables,
                units={decision-1,*(-u[0]-1 for u in units)},clauses=projected,
                retained=previous["retained"])


def flags_possible(flags,units,table_data):
    # Enumerate shared raw mode assignments, with at most one true
    # mode per tied pair and explicit zeroes on forced ordinary modes.
    ordered = [sorted(set(v for v in p if v is not None)) for p in flags]
    at = dict.fromkeys(units,0)
    def visit(i):
        if i==len(flags):
            bits = frozenset(j for j,v in at.items() if v)
            if all(bits & scope in masks for scope,masks in table_data):
                yield bits
            return
        a,b = flags[i]
        use = ordered[i]
        free = [j for j in use if j not in at]
        for bits in itertools.product((0,1),repeat=len(free)):
            for j,v in zip(free,bits,strict=True):
                at[j] = v
            if at.get(a,0)+at.get(b,0)<=1:
                yield from visit(i+1)
        for j in free:
            del at[j]
    return visit(0)


def new_clauses(flags,survived):
    clauses = set()
    for width in (1,2,3):
        for group in itertools.combinations(flags,width):
            seen = {tuple(i in selected for i in group) for selected in survived}
            for pattern in itertools.product((False,True),repeat=width):
                if pattern in seen:
                    continue
                row = tuple(-i-1 if state else i+1 for i,state in zip(group,pattern,strict=True))
                if any(short in clauses for k in range(1,width) for short in itertools.combinations(row,k)):
                    continue
                clauses.add(row)
    return sorted(clauses)


def scan(rows,ties,windows,state):
    window = windows[2]
    a,b = window["cells"]
    columns = list(zip(rows[a[0]][a[1]:a[2]],rows[b[0]][b[1]:b[2]],strict=True))
    local = [i for i,t in enumerate(ties) if t["policy"]==2]
    all_forms = {i:f for g,i,f in geo["state_rows"](rows,windows) if g==2}
    entries = []
    for i,j in itertools.combinations(range(len(columns)),2):
        if not 8<=j-i<=13 or columns[i]!=columns[j]:
            continue
        used = [state["pairs"][local[t-2]] for t in range(i+2,j+1)]
        flags = [[state["ids"].get(w) for w in p] for p in used]
        possible = sorted({v for p in flags for v in p if v is not None})
        priors = []
        for e in state["scopes"]:
            if e["window"]==2 and i<=e["relative"][0]<=e["relative"][1]<=j:
                assert set(e["flags"])<=set(possible)
                prior_masks = {frozenset(s["on"]) for s in e["cases"][0]["accepted"]}
                priors.append((set(e["flags"]),prior_masks))
        q = core["Quotient"](used+state["rank_rows"],list(range(83)),state["available"],state["ids"])
        vectors = []
        for p in range(i,j):
            (x,_,z),(u,_,v) = all_forms[p]
            row = np.zeros(P,dtype=np.int64)
            for c,w in [(x,-1),(z,1),(u,1),(v,-1)]:
                row[c] += w
            vectors.append(row)
        vectors = np.array(vectors)
        counts = Counter()
        keep = []
        start = time.monotonic()
        done = True
        for mask in flags_possible(flags,state["units"]&set(possible),priors):
            if time.monotonic()-start>=120:
                done = False
                break
            row = q.project(tuple(sorted(mask)))[4]
            if len({r.tobytes() for r in row})<83:
                counts["rank_collision"] += 1
            elif np.any(np.all(vectors@row%83==0,axis=1)):
                counts["state_collision"] += 1
            else:
                counts["survives"] += 1
                keep.append(mask)
        clauses = new_clauses(possible,keep) if done else []
        print(i,j,dict(counts),len(clauses),round(time.monotonic()-start,3),flush=True)
        entries.append(dict(offsets=[i,j],counts=dict(counts),complete=done,survives=[sorted(s) for s in keep],
                            clauses=clauses,scope=possible))
    return entries


def main():
    out = HERE/"result.json"
    assert not out.exists()
    rows = read(CORPUS)["full"]
    ties = read(TIES)["retained"]
    assert sum(map(len,rows.values()))==1036 and len(ties)==93
    windows = read(WINDOWS)["cases"][-1]["windows"]
    situation = prepare(rows,ties,windows)
    entries = scan(rows,ties,windows,situation)
    eligible = set(tuple(c) for e in entries for c in e["clauses"])
    with Solver(name="g4",bootstrap_with=situation["clauses"]) as engine:
        assert engine.solve()
        gained = [c for c in sorted(eligible) if engine.solve(assumptions=[-v for v in c])]
    inputs = [CORPUS,TIES,WINDOWS,SHORT,PROJ/"result.json",PROJ/"audit.json",PROJ/"check.py",
              COND/"geometry.py",HERE/"PLAN.md",Path(__file__).resolve()]
    out.write_text(json.dumps(dict(entries=entries,gained=gained,
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in inputs}),separators=(",",":"))+"\n",encoding="ascii")
    print("NEW",len(gained),flush=True)


if __name__=="__main__":
    main()
