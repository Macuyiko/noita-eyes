"""Global last-visit constraints for the reversible 83-slot tape."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import time

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"arbitrary_rewrite_tape/result.json"
CORPUS = ROOT/"data/corpus.json"
P = 83
SECONDS = 120
WORKERS = 16
sys.path.insert(0,str(HERE.parent/"arbitrary_rewrite_tape"))
from run import decode


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


class TapeModel:
    def __init__(self, rows):
        self.model = cp_model.CpModel()
        self.maps = [self.model.new_int_var(0,P-1,f"u_{a}") for a in range(P)]
        self.model.add_all_different(self.maps)
        self.equalities = {}
        self.paths = []
        self.revisits = []
        for panel, row in enumerate(rows):
            self.add_panel(panel,row)

    def equal(self, x,y):
        pair = (x,y)
        if pair not in self.equalities:
            bit = self.model.new_bool_var(f"map_{x}_{y}")
            self.model.add(self.maps[x]==y).only_enforce_if(bit)
            self.model.add(self.maps[x]!=y).only_enforce_if(~bit)
            self.equalities[pair] = bit
        return self.equalities[pair]

    def add_panel(self, panel,row):
        assert 3<=len(row)<=P*2
        m = self.model
        walk = [m.new_constant(0),m.new_constant(1)]
        right = [None,m.new_constant(1)]
        turn = [None,None]
        for t in range(2,len(row)):
            direction = m.new_bool_var(f"right_{panel}_{t}")
            rank = m.new_int_var(1,t,f"r_{panel}_{t}")
            change = self.equal(row[t-2],row[t])
            m.add(rank == walk[-1]+direction)
            m.add_bool_xor([right[-1],direction,~change])
            right.append(direction)
            walk.append(rank)
            turn.append(change)
        self.paths.append(right[1:])
        for t in range(4,len(row)):
            a,b,c,d,e = row[t-4:t+1]
            m.add_bool_or([~self.equal(b,d),self.equal(a,c),self.equal(c,e),self.equal(a,e)])

        revisit = 0
        for t in range(2,len(row)):
            later = []
            for i in range(t-2,-1,-1):
                gap = t-i
                if gap%2==0:
                    options = (gap//2,)
                elif gap>=P:
                    options = ((gap-P)//2,(gap+P)//2)
                else:
                    continue
                if gap==2:
                    same = turn[t]
                else:
                    events = []
                    for v in options:
                        bit = m.new_bool_var(f"hit_{panel}_{i}_{t}_{v}")
                        m.add(walk[t]-walk[i]==v).only_enforce_if(bit)
                        m.add(walk[t]-walk[i]!=v).only_enforce_if(~bit)
                        events.append(bit)
                    same = events[0]
                    if len(events)==2:
                        same = m.new_bool_var(f"wrap_{panel}_{i}_{t}")
                        for event in events:
                            m.add_implication(event,same)
                        m.add_bool_or([~same,*events])
                    m.add_bool_or([~same,self.equal(row[i],row[t]),*later])
                later.append(same)
                revisit += 1
        self.revisits.append(revisit)


def validate_candidate(rows,key):
    values = [decode(row,key) for row in rows]
    return all(value is not None for value in values),values


def solve(tag,rows,known=None):
    problem = TapeModel(rows)
    model = problem.model
    if known is not None:
        for x,y in enumerate(known):
            model.add(problem.maps[x]==y)
    assert not model.validate()
    proto = model.proto
    metrics = dict(vars=len(proto.variables),constraints=len(proto.constraints),
                   comparisons=sum(problem.revisits))
    if known is not None:
        # Separate sanity check, without sharing assignments or solver state.
        solver = cp_model.CpSolver()
        solver.parameters.num_workers=WORKERS
        solver.parameters.max_time_in_seconds=12
        native = solver.solve(model)
        assert native in (cp_model.FEASIBLE,cp_model.OPTIMAL)
        assert [solver.value(u) for u in problem.maps]==known
        okay,values = validate_candidate(rows,known)
        assert okay
        directions = [[1 if solver.value(r) else -1 for r in path] for path in problem.paths]
        assert [value["moves"] for value in values]==directions
        return dict(metrics=metrics,status=solver.status_name(native),seconds=solver.wall_time)

    started = time.monotonic()
    runs = []
    logs = HERE/f"{tag}.log"
    with logs.open("w",encoding="utf-8",newline="\n") as output:
        # A fixed restart allowance is shared across all runs.
        for attempt in range(8):
            left = SECONDS - (time.monotonic()-started)
            if left <= 0.1:
                break
            s = cp_model.CpSolver()
            s.parameters.num_workers=WORKERS
            s.parameters.max_time_in_seconds=left
            s.parameters.log_search_progress=True
            s.parameters.log_to_stdout=False
            s.parameters.random_seed=111400+attempt
            active = []

            def log(line):
                output.write(line)
                if "Starting search at" in line:
                    active.append(line.strip())
                    output.flush()
                    print(tag,line.strip(),flush=True)

            s.log_callback=log
            status = s.solve(model)
            result = dict(status=s.status_name(status),seconds=s.wall_time,
                          active=bool(active),branches=s.num_branches,conflicts=s.num_conflicts)
            runs.append(result)
            if status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):
                break
            key = [s.value(u) for u in problem.maps]
            physical,values = validate_candidate(rows,key)
            result["key"] = key
            result["physical"] = physical
            if physical:
                assert [[1 if s.value(r) else -1 for r in path] for path in problem.paths] == [
                    item["moves"] for item in values]
                break
            # This exact full-key exclusion leaves every physical key intact.
            # Directions are uniquely determined by the key and the ciphertext,
            # so choosing a different route cannot fix this candidate.
            model.add_forbidden_assignments(problem.maps,[key])
    print(tag,[(r["status"],r["active"],r["branches"]) for r in runs],flush=True)
    return dict(metrics=metrics,runs=runs,log_sha256=sha(logs),
                outer_seconds=time.monotonic()-started)


def main():
    receipt = json.loads(PRIOR.read_bytes())
    assert sha(CORPUS)==receipt["corpus_sha256"]
    eyes = list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,eyes))==1036
    controls = []
    for p in receipt["plants"]:
        train = p["rows"][:7]
        tag = str(p["seed"])
        print(tag,"known-key preflight",flush=True)
        preflight = solve(tag,train,p["update"])
        print(tag,preflight,flush=True)
        blind = solve(tag,train)
        key = next((r["key"] for r in blind["runs"] if r.get("physical")),None)
        if key is not None:
            reserve = [decode(row,key) for row in p["rows"][-2:]]
            exact = all(item and item["moves"]==moves for item,moves in zip(reserve,p["moves"][-2:]))
        else:
            exact = False
        controls.append(dict(seed=p["seed"],preflight=preflight,blind=blind,reserve_exact=exact))
        result=dict(corpus_sha256=sha(CORPUS),prior_sha256=sha(PRIOR),source_sha256=sha(Path(__file__)),
                    controls=controls,candidate_limit=8,seconds=SECONDS,workers=WORKERS,
                    coordinates="zero-based header-inclusive; raw0 is the first tape read")
        (HERE/"controls.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")
    gate = all(case["reserve_exact"] for case in controls)
    result["gate"] = gate
    result["target"] = {}
    if gate:
        for start in (0,1):
            result["target"][str(start)] = solve(f"eyes_{start}",[row[start:] for row in eyes])
    (HERE/"result.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
