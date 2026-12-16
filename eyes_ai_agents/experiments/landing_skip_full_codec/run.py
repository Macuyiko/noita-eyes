import hashlib
import json
import runpy
from collections import defaultdict
from pathlib import Path

import ortools
from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REL = HERE.parent/"landing_skip_relative_modes"
TRANS = HERE.parent/"landing_skip_translation_states"
SHORT = HERE.parent/"landing_skip_short_returns"
LOG = HERE.parent/"landing_skip_chord_logs"
LOW = HERE.parent/"landing_skip_low_rank"
DRIFT = HERE.parent/"landing_skip_isomorph_controls/drift.json"
code = runpy.run_path(str(REL/"run.py"))
driver = code["driver"]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path,value):
    path.write_text(json.dumps(value,indent=2)+"\n",encoding="ascii")


def replay(rows,loc,ring,book):
    assert sorted(ring)==list(range(P)) and ring[:2]==[17,36]
    legal = set(book)
    assert 0 in legal and not any(2*u%P in legal for u in legal if u)
    rank = {label:i for i,label in enumerate(ring)}
    inputs,skipped = {},{}
    for name,row in rows.items():
        for t in range(3,len(row)):
            a,b,c = (rank[label] for label in row[t-2:t+1])
            possible = []
            for u in legal:
                next_ = (a+u)%P
                if (next_ if next_!=b else (next_+u)%P)==c:
                    inverse = (c-u)%P
                    assert (inverse if inverse!=b else (inverse-u)%P)==a
                    possible.append(u)
            assert len(possible)==1
            u = possible[0]
            inputs[name,t] = u
            skipped[tuple(row[t-2:t+1])] = (a+u)%P==b
    assert len(inputs)==1009
    assert all(inputs[tuple(e["cells"][0])]==inputs[tuple(e["cells"][1])] for e in loc)
    return inputs,skipped


def normalize(ring,book):
    start = ring.index(17)
    scale = pow((ring.index(36)-start)%P,-1,P)
    result = [None]*P
    for i,c in enumerate(ring):
        result[(i-start)*scale%P] = c
    return result,sorted(scale*u%P for u in book)


def build(rows,loc,dataset,library,rank_extensions):
    words,pairs,labels,available,ids = driver["prepare"](rows,loc)
    model = cp_model.CpModel()
    ranks = [model.new_int_var(0,82,f"q_{c}") for c in range(P)]
    model.add_all_different(ranks)
    model.add(ranks[17]==0)
    model.add(ranks[36]==1)
    book = [model.new_bool_var(f"uses_{u}") for u in range(P)]
    model.add(book[0]==1)
    for u in range(1,P):
        model.add_bool_or([~book[u],~book[2*u%P]])
    groups = defaultdict(set)
    for a,b,c in words.values():
        if a!=c:
            groups[a,c].add(b)
    segments,inputs,marked = {},{},{}
    # Shared modular distances avoid giving the two orientations
    # independent rank representations.
    for a,c in sorted(groups):
        left,right = sorted((a,c))
        key = (left,right)
        if key not in segments:
            v = model.new_int_var(1,82,f"chord_{left}_{right}")
            wraps = model.new_bool_var(f"wrap_{left}_{right}")
            model.add(v==ranks[right]-ranks[left]+P*wraps)
            segments[key] = v
        direction = segments[key] if a<c else P-segments[key]
        u = model.new_int_var(1,82,f"input_{a}_{c}")
        model.add_element(u,book,1)
        inputs[a,c] = u
        if len(groups[a,c])>1:
            model.add(u==direction)
        else:
            b = next(iter(groups[a,c]))
            choice = model.new_bool_var(f"skip_{a}_{b}_{c}")
            marked[a,b,c] = choice
            model.add(u==direction).only_enforce_if(~choice)
            wrap_first = model.new_bool_var(f"midpoint_wrap_{a}_{b}_{c}")
            wrap_both = model.new_bool_var(f"double_wrap_{a}_{b}_{c}")
            model.add(u==ranks[b]-ranks[a]+P*wrap_first).only_enforce_if(choice)
            model.add(2*u==direction+P*wrap_both).only_enforce_if(choice)
    trans = [model.new_bool_var(f"translation_{k}") for k in range(3)]
    for item in dataset["joint"]:
        if item["proof"] and item["mask"].bit_count()<=2:
            model.add_bool_or([~trans[g] for g in range(3) if item["mask"]>>g&1])
    for w in dataset["windows"]:
        group = w["policy"]
        p,a,b = w["cells"][0]
        q,c,d = w["cells"][1]
        x,y = rows[p][a:b],rows[q][c:d]
        for j in range(1,len(x)):
            gap = ranks[y[j]]-ranks[y[j-1]]-ranks[x[j]]+ranks[x[j-1]]
            model.add_linear_expression_in_domain(gap,cp_model.Domain.from_values([-83,0,83])
                                                  ).only_enforce_if(trans[group])
            model.add_linear_expression_in_domain(gap,cp_model.Domain.from_intervals(
                [(-164,-84),(-82,-1),(1,82),(84,164)])).only_enforce_if(~trans[group])
    bits = [marked[w] for w in available]
    relative = []
    for i,(l,r) in enumerate(pairs):
        model.add(inputs.get((l[0],l[2]),0)==inputs.get((r[0],r[2]),0))
        u,v = model.new_bool_var(f"positive_{i}"),model.new_bool_var(f"negative_{i}")
        model.add(u+v<=1)
        left,right = marked.get(l,0),marked.get(r,0)
        model.add(left-right==u-v)
        relative.append((u,v))
    for x,allowed in dataset["logs"]:
        ordered = sorted(x)
        model.add_allowed_assignments([bits[j] for j in ordered],
                                      [[int(j in state) for j in ordered] for state in allowed])
    for o in dataset["drift"]["obligations"]:
        for chain in o["chains"]:
            model.add_bool_or([v for j in chain for v in relative[j]]).only_enforce_if(~trans[o["window"]])
    for e in dataset["short"]["entries"]:
        rows_ = []
        for i,allowed in enumerate(e["cases"]):
            for selected in allowed["accepted"]:
                rows_.append([i]+[int(j in selected["on"]) for j in e["flags"]])
        model.add_allowed_assignments([trans[e["window"]],*[bits[j] for j in e["flags"]]],rows_)
    legacy = {code["blocking"](pairs,ids,p["selected"],p["rule"]["rank"])
              for p in library["proofs"] if p["rule"].get("rank") is not None}
    for p in rank_extensions:
        clause = code["blocking"](pairs,ids,p["selected"],p["certificate"])
        assert list(clause)==p["clause"]
        legacy.add(clause)
    literals = bits+[v for pair in relative for v in pair]
    for clause in sorted(legacy):
        model.add_bool_or([literals[v-1] if v>0 else ~literals[-v-1] for v in clause])
    assert not model.validate()
    return model,ranks,book,bits,available,dict(chords=len(segments),directions=len(inputs),
        total_modes=len(marked),tied_modes=len(bits),rank_clauses=len(legacy),model_variables=len(model.proto.variables),
        model_constraints=len(model.proto.constraints),model_sha256=digest(str(model.proto).encode()))


def cp(threads,sec):
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = threads
    solver.parameters.max_time_in_seconds = sec
    solver.parameters.random_seed = 953
    return solver


def pin(model,ranks,book,ring,codes):
    pinned = model.clone()
    active = set(codes)
    for i,c in enumerate(ring):
        pinned.add(pinned.get_int_var_from_proto_index(ranks[c].index)==i)
    for u,v in enumerate(book):
        pinned.add(pinned.get_bool_var_from_proto_index(v.index)==(u in active))
    solver = cp(1,10)
    status = solver.solve(pinned)
    assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    return solver.status_name(status)


def solve(label,built,rows,loc,sec,known=None):
    base,ranks,book,bits,available,_ = built
    model = base.clone()
    supplied = 0
    if known is not None:
        for w,v in zip(available,bits,strict=True):
            model.add(model.get_bool_var_from_proto_index(v.index)==known[w])
            supplied += 1
    solver = cp(16,sec)
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = HERE/f"{label}.log"
    with log.open("w",encoding="ascii") as stream:
        solver.log_callback = lambda line:stream.write(line+"\n")
        status = solver.solve(model)
    rec = dict(label=label,status=solver.status_name(status),wall=solver.wall_time,
               supplied=supplied,branches=solver.num_branches,conflicts=solver.num_conflicts,
               log_sha256=digest(log.read_bytes()),model_sha256=digest(str(model.proto).encode()))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        ring = sorted(range(P),key=lambda c:solver.value(ranks[c]))
        codes = [u for u,v in enumerate(book) if solver.value(v)]
        decoded,modes = replay(rows,loc,ring,codes)
        assert all(modes[w]==bool(solver.value(v)) for w,v in zip(available,bits,strict=True))
        rec.update(ring=ring,book=codes,used=len(set(decoded.values())),
                   inputs_sha256=digest(bytes(decoded.values())),key_sha256=digest(bytes(ring)))
    print(label,rec["status"],round(rec["wall"],3),rec["branches"],rec["conflicts"],flush=True)
    return rec


def main():
    path = HERE/"result.json"
    assert not path.exists() and ortools.__version__=="9.15.6755"
    corpus,src,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    locations = read(policy)["retained"]
    assert [sum(x["policy"]==k for x in locations) for k in range(3)]==[30,31,32]
    sources = read(src)
    rows = [s["rows"] for s in sources]+[read(corpus)["full"]]
    files = [TRANS/"result.json",TRANS/"joint.json",LOG/"result.json",LOG/"audit.json",DRIFT,
             SHORT/"result.json",LOW/"result.json"]
    windows,joint,logs,audit,drift,short,lib = (read(f)["cases"] for f in files)
    past = [REL/"result.json",TRANS/"sat.json",SHORT/"split.json"]
    rank_extensions = [p for c in read(past[0])["cases"] for p in c["fresh"]]+read(past[1])["fresh"]
    rank_extensions += [p for c in read(past[2])["cases"] for p in c["fresh"]]
    deps = [corpus,src,policy,*files,*past,REL/"run.py",HERE/"PLAN.md",Path(__file__).resolve()]
    output = dict(preflight=[],outcomes=[],hashes={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in deps})
    models,truth = [],[]
    for i,data in enumerate(rows):
        assert sum(map(len,data.values()))==1036
        entries = dict(windows=windows[i]["windows"],joint=joint[i],drift=drift[i],short=short[i])
        entries["logs"] = code["core"]["COMBINED"]["local_domains"](logs[i],audit[i],short[i]["available"])
        built = build(data,locations,entries,lib[i],rank_extensions if i==2 else [])
        info = built[-1]
        if i<2:
            ring,book = normalize(sources[i]["ring"],sources[i]["codes"])
            _,modes = replay(data,locations,ring,book)
            truth.append(modes)
            info.update(pinned=pin(*built[:3],ring,book),normalized_key_sha256=digest(bytes(ring)),
                        normalized_book_sha256=digest(bytes(book)))
        output["preflight"].append(info)
        models.append(built)
        print("model",i,info["model_variables"],info["model_constraints"],info.get("pinned"),flush=True)
    save(path,output)
    for i in range(2):
        output["outcomes"].append(solve(f"control{i}",models[i],rows[i],locations,45))
        save(path,output)
    if all("ring" in r for r in output["outcomes"]):
        output["outcomes"].append(solve("eyes",models[2],rows[2],locations,60))
        save(path,output)
    else:
        output["outcomes"].append(dict(label="eyes",status="NOT_RUN_CONTROL_GATE"))
        save(path,output)
        for i in range(2):
            output["outcomes"].append(solve(f"oracle{i}",models[i],rows[i],locations,25,truth[i]))
            save(path,output)


if __name__=="__main__":
    main()
