from hashlib import sha256
import json
from pathlib import Path

from z3 import (And, BitVec, BitVecVal, Bool, Distinct, If, Implies, SolverFor,
                UGE, ULT, is_true, sat, simplify)

from bitvector import HERE, ROOT, N, K, SHIFT, physical, plant, tie_groups


def inverse(p,flip):
    before_flip = If(And(flip,UGE(p,K)),N+K-1-p,p)
    return If(UGE(before_flip,SHIFT),before_flip-SHIFT,before_flip+(N-SHIFT))


def solve(rows,groups):
    solver = SolverFor("QF_BV")
    solver.set(timeout=25_000,random_seed=565)
    classes = [Bool(f"class{i}") for i in range(K)]
    alias = {cell:f"word{g}" for g,group in enumerate(groups) for cell in group}
    names = [[alias.get((p,t),f"head{p}_{t}") for t in range(len(row))]
             for p,row in enumerate(rows)]
    heads = {name:BitVec(name,7) for name in sorted({name for row in names for name in row})}
    moves = {name:Bool("move_"+name) for name in heads}
    for name,head in heads.items():
        solver.add(ULT(head,K))
        solver.add(*(Implies(head==i,moves[name]==bit) for i,bit in enumerate(classes)))
    memo = {}
    entries = []
    steps = 0
    for row,seq in zip(rows,names):
        origin = {}
        for t,(card,name) in enumerate(zip(row,seq)):
            pos = heads[name]
            if t:
                pos = pos+(N-SHIFT)
                for prior in reversed(seq[:t-1]):
                    steps += 1
                    key = (pos.get_id(),prior)
                    if key not in memo:
                        nxt = BitVec(f"back{len(memo)}",7)
                        solver.add(nxt==inverse(pos,moves[prior]))
                        memo[key] = nxt
                    pos = memo[key]
            if card in origin:
                solver.add(origin[card]==pos)
            else:
                origin[card] = pos
        solver.add(Distinct(*origin.values()))
        entries.append(origin)
    verdict = solver.check()
    result = dict(status=str(verdict).upper(),shared_steps=len(memo),unshared_steps=steps)
    stats = solver.statistics()
    result["statistics"] = {name:stats.get_key_value(name) for name in stats.keys()
                             if name in ("time","sat conflicts","sat decisions","memory")}
    if verdict==sat:
        model = solver.model()
        flags = [int(is_true(model.eval(bit,model_completion=True))) for bit in classes]
        resets,decoded = [],[]
        for row,seq,origin in zip(rows,names,entries):
            placed = {model.eval(pos).as_long():card for card,pos in origin.items()}
            spare = iter(sorted(set(range(N))-origin.keys()))
            reset = [placed[i] if i in placed else next(spare) for i in range(N)]
            actual = physical(row,reset,flags)
            assert actual==[model.eval(heads[name]).as_long() for name in seq]
            resets.append(reset)
            decoded.append(actual)
        assert all(len({decoded[p][t] for p,t in group})==1 for group in groups)
        result.update(resets=resets,classes=flags,heads=decoded,
                      key_hash=sha256(bytes(sum(resets,[])+flags)).hexdigest())
    return result


if __name__=="__main__":
    deck = list(range(N))
    cut = deck[-SHIFT:]+deck[:-SHIFT]
    for bit in (False,True):
        layout = cut[:K]+cut[K:][::-1] if bit else cut
        assert all(simplify(inverse(BitVecVal(i,7),bit)).as_long()==card
                   for i,card in enumerate(layout))
    assert solve([[0,0],[1]],[])["status"]=="UNSAT"
    source = ROOT/"data/corpus.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    tails = [raw["W1"][40:],raw["E2"][45:]]
    results = {}
    for gap in (11,12):
        rows,digest = plant(gap)
        groups = tie_groups(gap)
        original = solve(rows,groups)
        renamed = solve([[(17*x+5)%N for x in row] for row in rows],groups)
        assert all(case["status"]!="UNSAT" for case in (original,renamed))
        print(gap,"plant",original["status"],renamed["status"],
              original["shared_steps"],original["unshared_steps"],flush=True)
        target = None
        if "resets" in renamed:
            inverse_labels = {((17*x+5)%N):x for x in range(N)}
            reset = [[inverse_labels[x] for x in deck] for deck in renamed["resets"]]
            assert [physical(row,deck,renamed["classes"]) for row,deck in zip(rows,reset)]==renamed["heads"]
        if "resets" in original or "resets" in renamed:
            target = solve([tails[0][:56],tails[1][:59]],groups)
            if "resets" in target:
                target["frozen_lengths"] = [len(physical(row,deck,target["classes"]))
                                            for row,deck in zip(tails,target["resets"])]
            print(gap,"target",target["status"],flush=True)
        results[gap] = dict(original=original,renamed=renamed,target=target,plant_hash=digest)
    paths = (source,HERE/"FACTORED_PLAN.md",HERE/"bitvector.py",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"factored_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                    indent=2)+"\n")
