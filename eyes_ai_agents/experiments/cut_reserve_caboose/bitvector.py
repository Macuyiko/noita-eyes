from hashlib import sha256
import json
from pathlib import Path
from random import Random

from z3 import (And, BitVec, BitVecVal, Bool, Distinct, If, Implies, Not,
                SolverFor, UGE, ULT, is_true, sat, simplify, unsat)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K,SHIFT = 83,39,39
TIMEOUT = 20_000


def tie_groups(gap):
    return [[(0,d+2*(d>=gap)),(0,30+d+2*(d>=gap)),(1,d),(1,35+d)]
            for d in range(24)]


def cut(p):
    added = p+SHIFT
    return If(UGE(added,N),added-N,added)


def transport(p,flip):
    after = cut(p)
    return If(And(flip,UGE(after,K)),N+K-1-after,after)


def physical(row,reset,classes):
    deck = reset.copy()
    heads = []
    for eye in row:
        head = deck.index(eye)
        if head>=K:
            break
        heads.append(head)
        deck = deck[-SHIFT:]+deck[:-SHIFT]
        if classes[head]:
            deck[K:] = deck[K:][::-1]
    return heads


def solve(rows,groups):
    solver = SolverFor("QF_BV")
    solver.set(timeout=TIMEOUT,random_seed=565)
    classes = [Bool(f"class{i}") for i in range(K)]
    aliases = {cell:f"word{g}" for g,group in enumerate(groups) for cell in group}
    head_names = [[aliases.get((p,i),f"head{p}_{i}") for i in range(len(row))]
                  for p,row in enumerate(rows)]
    names = sorted({name for panel in head_names for name in panel})
    heads = {name:BitVec(name,7) for name in names}
    moves = {name:Bool("move_"+name) for name in names}
    for name in names:
        h,bit = heads[name],moves[name]
        solver.add(ULT(h,K))
        solver.add(*(Implies(h==i,bit==flag) for i,flag in enumerate(classes)))
    entries = []
    positions = 0
    for p,row in enumerate(rows):
        stop = {card:i for i,card in enumerate(row)}
        positions += sum(t+1 for t in stop.values())
        states = [{card:heads[head_names[p][t]] if row[t]==card else BitVec(f"p{p}_{t}_{card}",7)
                   for card,last in sorted(stop.items()) if t<=last}
                  for t in range(len(row))]
        entries.append(states[0])
        solver.add(Distinct(*states[0].values()))
        solver.add(*(ULT(pos,N) for pos in states[0].values()))
        for t in range(len(row)-1):
            for card,after in states[t+1].items():
                before = states[t][card]
                if row[t+1]==card:
                    solver.add(after==cut(before))
                else:
                    solver.add(after==transport(before,moves[head_names[p][t]]))
    status = solver.check()
    out = dict(status=str(status).upper(),positions=positions,head_variables=len(names))
    stats = solver.statistics()
    out["statistics"] = {name:stats.get_key_value(name) for name in stats.keys()
                         if name in ("time","sat conflicts","sat decisions","memory")}
    if status==sat:
        model = solver.model()
        flags = [int(is_true(model.eval(x,model_completion=True))) for x in classes]
        resets = []
        decoded = []
        for p,row in enumerate(rows):
            placed = {model.eval(pos).as_long():card for card,pos in entries[p].items()}
            spare = iter(sorted(set(range(N))-entries[p].keys()))
            reset = [placed[i] if i in placed else next(spare) for i in range(N)]
            actual = physical(row,reset,flags)
            assert actual==[model.eval(heads[name]).as_long() for name in head_names[p]]
            resets.append(reset)
            decoded.append(actual)
        assert all(len({decoded[p][t] for p,t in group})==1 for group in groups)
        out.update(resets=resets,classes=flags,heads=decoded,
                   key_hash=sha256(bytes(sum(resets,[])+flags)).hexdigest())
    elif status!=unsat:
        out["reason"] = solver.reason_unknown()
    return out


def plant(gap):
    rng = Random(564+gap)
    classes = [rng.randrange(2) for _ in range(K)]
    resets = [rng.sample(range(N),N) for _ in range(2)]
    word = rng.choices(range(K),k=24)
    a,b = [word[:gap]+rng.choices(range(K),k=2)+word[gap:] for _ in range(2)]
    inputs = [a+rng.choices(range(K),k=4)+b,word+rng.choices(range(K),k=11)+word]
    rows = []
    for deck,seq in zip(resets,inputs):
        deck = deck.copy()
        row = []
        for head in seq:
            row.append(deck[head])
            deck = deck[-SHIFT:]+deck[:-SHIFT]
            if classes[head]:
                deck[K:] = deck[K:][::-1]
        rows.append(row)
    return rows,sha256(bytes(sum(resets,[])+classes)).hexdigest()


def verify_moves():
    deck = list(range(N))
    shifted = deck[-SHIFT:]+deck[:-SHIFT]
    for bit in (0,1):
        after = shifted[:K]+shifted[K:][::-1] if bit else shifted
        assert all(simplify(transport(BitVecVal(i,7),bool(bit))).as_long()==after.index(i)
                   for i in range(N))


if __name__=="__main__":
    verify_moves()
    assert solve([[0,0],[1]],[])["status"]=="UNSAT"
    source = ROOT/"data/corpus.json"
    parent = HERE/"result.json"
    prior = json.loads(parent.read_bytes())["results"]
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    tails = [raw["W1"][40:],raw["E2"][45:]]
    cases = {}
    for gap in (11,12):
        rows,digest = plant(gap)
        assert digest==prior[str(gap)]["plant_hash"]
        groups = tie_groups(gap)
        original = solve(rows,groups)
        renamed = solve([[(17*x+5)%N for x in row] for row in rows],groups)
        assert all(c["status"]!="UNSAT" for c in (original,renamed))
        print("plant",gap,original["status"],renamed["status"],flush=True)
        target = None
        if "resets" in renamed:
            inverse = {((17*x+5)%N):x for x in range(N)}
            reset = [[inverse[x] for x in deck] for deck in renamed["resets"]]
            assert [physical(row,deck,renamed["classes"]) for row,deck in zip(rows,reset)]==renamed["heads"]
        if "resets" in original or "resets" in renamed:
            target = solve([tails[0][:56],tails[1][:59]],groups)
            if "resets" in target:
                target["frozen_lengths"] = [len(physical(row,deck,target["classes"]))
                                            for row,deck in zip(tails,target["resets"])]
            print("target",gap,target["status"],target["statistics"],flush=True)
        cases[gap] = dict(original=original,renamed=renamed,target=target,plant_hash=digest)
    paths = (source,parent,HERE/"BITVECTOR_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"bitvector_result.json").write_text(json.dumps(dict(cases=cases,hashes=hashes),
                                                     indent=2)+"\n")
