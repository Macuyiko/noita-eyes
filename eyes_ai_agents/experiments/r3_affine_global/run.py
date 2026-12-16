"""Global CP-SAT recovery using the two-coordinate affine deck state."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from ortools import __version__ as ortools_version
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"r3_shape_recovery"
SOURCE = PRIOR/"1.json"
sys.path.insert(0,str(PRIOR))
from solver import Recovery, bits, decode

P = 83
K = 37


def sha(data):
    return hashlib.sha256(data).hexdigest()


def wrap(model,equality,lead,base,delta,limit,name,active):
    count = model.new_int_var(0,limit,name)
    model.add(equality == base+delta-P*count).only_enforce_if(active)
    model.add(count == 0).only_enforce_if(~active)
    return count


def chart_of(solver, positions):
    q = [-1]*P
    for label,var in enumerate(positions):
        q[solver.value(var)] = label
    assert sorted(q) == list(range(P))
    return q


def anchor_scheduling(plant,engine):
    domain = [engine.all]*P
    for p in plant["fit"]:
        order = list(range(P))
        for c,h in zip(plant["ciphertext"][p],plant["tapes"][p],strict=True):
            legal = order[:1] if h == 0 else order[1:K]
            domain[c] &= sum(1<<i for i in legal)
            order = [order[j] for j in plant["updates"][h == 0]]
    given = plant["key"]
    assert all(domain[c]>>i&1 for i,c in enumerate(given))
    alternate = None
    alternatives = 0
    for i,c in enumerate(given):
        for j in bits(domain[c]):
            if j != i:
                restricted = domain.copy()
                restricted[c] = 1<<j
                other = engine.matching(restricted)
                if other:
                    alternatives += 1
                    alternate = other
    return dict(domain_sizes=[x.bit_count() for x in domain],other_supported_edges=alternatives,
                unique=alternate is None,alternate_chart=alternate)


def build(plant, kind, oracle):
    model = cp_model.CpModel()
    normal,trigger = plant["updates"]
    stride,shift = normal[0],trigger[0]
    gain = (trigger[1]-trigger[0])%P
    assert normal == [(j+stride)%P for j in range(P)]
    assert trigger == [(gain*j+shift)%P for j in range(P)]
    engine = Recovery({n:plant["ciphertext"][n] for n in plant["fit"]},K,plant["updates"],plant["ties"])
    narrowed = engine.restrict([engine.all]*P,engine.roots,tuple(range(P)))
    assert narrowed is not None
    positions = [model.new_int_var_from_domain(cp_model.Domain.from_values(list(bits(mask))),f"q{c}")
                 for c,mask in enumerate(narrowed)]
    model.add_all_different(positions)
    incoming = {}
    parent = {}
    flags, read, a_by_node, b_by_node = {},{},{},{}
    for i,visible in enumerate(engine.nodes):
        for j in visible.children:
            parent[j] = i
    gain_sets = {-1:{1}}
    incoming[-1] = (model.new_constant(1),model.new_constant(0))
    for i,visible in enumerate(engine.nodes):
        back = parent.get(i,-1)
        a,b = incoming[back]
        a_by_node[i],b_by_node[i] = a,b
        mode = model.new_bool_var(f"trigger{i}")
        flags[i] = mode
        if len(visible.labels) > 1:
            model.add(mode == 0)
        if oracle:
            p,t = visible.cells[0]
            model.add(mode == int(plant["tapes"][p][t] == 0))
        for c in visible.labels:
            h = model.new_int_var(0,K-1,f"head{i}.{c}")
            read[i,c] = h
            model.add(h == 0).only_enforce_if(mode)
            model.add(h > 0).only_enforce_if(~mode)
            model.add(positions[c] == b).only_enforce_if(mode)
            model.add(positions[c] != b).only_enforce_if(~mode)
            if kind == "bits":
                head_bits, terms = [], []
                for j in range((K-1).bit_length()):
                    flag = model.new_bool_var(f"bit{i}.{c}.{j}")
                    term = model.new_int_var(0,P-1,f"factor{i}.{c}.{j}")
                    model.add(term == a).only_enforce_if(flag)
                    model.add(term == 0).only_enforce_if(~flag)
                    head_bits.append((1<<j)*flag)
                    terms.append((1<<j)*term)
                model.add(h == sum(head_bits))
                product = sum(terms)
            else:
                product = model.new_int_var(0,(P-1)*(K-1),f"product{i}.{c}")
                model.add_multiplication_equality(product,[a,h])
            wrap(model,positions[c],a,b,product,K,f"readWrap{i}.{c}",~mode)
        if not visible.children:
            continue
        reachable = gain_sets[back].copy()
        if len(visible.labels) == 1:
            reachable |= {gain*m%P for m in gain_sets[back]}
        gain_sets[i] = reachable
        nxt = model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(reachable)),f"a{i}")
        intercept = model.new_int_var(0,P-1,f"b{i}")
        incoming[i] = (nxt,intercept)
        model.add(nxt == a).only_enforce_if(~mode)
        wrap(model,nxt,a,0,gain*a,gain-1,f"stepGain{i}",mode)
        wrap(model,intercept,a,b,stride*a,stride,f"stepNormal{i}",~mode)
        wrap(model,intercept,a,b,shift*a,shift,f"stepTrigger{i}",mode)
    return model,positions,flags,read,a_by_node,b_by_node,engine


def run(config):
    plant = json.loads(SOURCE.read_bytes())
    oracle = config == "oracle"
    kind = "bits" if config == "bits" else "native"
    model,positions,flags,heads,multipliers,intercepts,engine = build(plant,kind,oracle)
    status = model.validate()
    assert not status,status
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = 30 if oracle else 85
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    solver.parameters.random_seed = 115800
    logpath = HERE/f"{config}.log"
    with logpath.open("w",encoding="utf-8") as file:
        def log(line):
            file.write(line+"\n")
            if "Starting search" in line:
                file.flush()
                print(config,line.strip(),flush=True)
        solver.log_callback = log
        result = solver.solve(model)
    outcome = None
    matcher = anchor_scheduling(plant,engine) if oracle else None
    if result in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        q = chart_of(solver,positions)
        out = decode(q,plant["ciphertext"],K,plant["updates"])
        assert all(len(out[p]) == len(plant["tapes"][p]) for p in plant["fit"])
        states = [[solver.value(flags[i]),solver.value(multipliers[i]),solver.value(intercepts[i])]
                  for i in range(len(engine.nodes))]
        outcome = dict(deck=q,deck_sha256=sha(bytes(q)),states=states,
                       heads=[[i,c,solver.value(v)] for (i,c),v in heads.items()],
                       reserve={p:[len(out[p]),sum(a==b for a,b in zip(out[p],plant["tapes"][p]))]
                                for p in plant["reserve"]},
                       chart_slots=sum(a==b for a,b in zip(q,plant["key"],strict=True)))
    native = logpath.read_bytes()
    earliest = re.search(rb"Starting search at ([0-9.]+)s",native)
    stats = dict(status=solver.status_name(result),seconds=solver.wall_time,branches=solver.num_branches,
                 conflicts=solver.num_conflicts,search_started=float(earliest[1]) if earliest else None,
                 variables=len(model.proto.variables),constraints=len(model.proto.constraints),log_sha256=sha(native))
    receipt = dict(config=config,outcome=outcome,known_trigger_chart=matcher,stats=stats,ortools=ortools_version,
                   hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in
                           (SOURCE,Path(__file__),HERE/"PLAN.md",PRIOR/"solver.py",ROOT/"data/corpus.json")})
    (HERE/f"{config}.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")
    print(config,stats,(outcome["chart_slots"],outcome["reserve"]) if outcome else None,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("config",choices=("oracle","native","bits"))
    run(parser.parse_args().config)
