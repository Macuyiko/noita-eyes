"""Run a full-panel R3 recovery gate and complete tiny-key calibrations."""

import argparse
import hashlib
import json
import random
import sys
from itertools import permutations
from pathlib import Path
from time import monotonic

from solver import Recovery, decode

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.right_update_trigger_screen.run import generate_planted_plaintexts

CORPUS = ROOT/"data/corpus.json"
P = 83
WIDTH = 37
TRAIN = ("E1","W1","E2","W2","E3","E4","E5")
RESERVE = ("W3","W4")
TIES = (("E1","W1",49),("E4","E5",43))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(deck, tapes, updates):
    out = {}
    for name,row in tapes.items():
        state = list(deck)
        out[name] = []
        for i in row:
            out[name].append(state[i])
            state = [state[j] for j in updates[i == 0]]
    return out


def shaped(tapes, ties):
    return all([x == 0 for x in tapes[a][:n]] == [x == 0 for x in tapes[b][:n]] for a,b,n in ties)


def control(i, lengths):
    rng = random.Random(115500+i)
    p0 = rng.sample(range(P),P)
    normal = [(k+37)%P for k in range(P)]
    if i == 0:
        front = rng.sample(range(1,P),WIDTH)
        tail = sorted(set(range(P))-set(front))
        rng.shuffle(tail)
        trigger = front+tail
    else:
        trigger = [(2*k+1)%P for k in range(P)]
    updates = (normal,trigger)
    for h in range(WIDTH):
        assert h not in updates[h == 0][:WIDTH]
    tapes = generate_planted_plaintexts(115510+i)
    for p,row in tapes.items():
        assert len(row) == lengths[p]-1
    for t in range(40,43):
        if tapes["E4"][t] == 0:
            tapes["E5"][t] = 0
        elif tapes["E5"][t] == 0:
            tapes["E5"][t] = rng.randrange(1,27)
    assert shaped(tapes,TIES)
    rows = encode(p0,tapes,updates)
    assert all(a != b for row in rows.values() for a,b in zip(row,row[1:]))
    return p0,updates,tapes,rows


def hinted(engine, tapes):
    hints = {}
    for i,node in enumerate(engine.nodes):
        truth = {int(tapes[p][at] == 0) for p,at in node.cells}
        assert len(truth) == 1
        hints[i] = truth.pop()
    return hints


def tiny():
    results = []
    for i in range(8):
        rng = random.Random(115520+i)
        n,k = 7,3
        updates = ([(j+3)%n for j in range(n)],[(j*2+1)%n for j in range(n)])
        p0 = rng.sample(range(n),n)
        shape = [rng.randrange(2) for _ in range(6)]
        tapes = {name:[0 if flag else rng.randrange(1,k) for flag in shape]
                 for name in ("A","B")}
        tapes["C"] = [rng.randrange(k) for _ in shape]
        ciphertext = encode(p0,tapes,updates)
        if i%2:
            ciphertext["B"][1] = (ciphertext["B"][1]+1)%n
        ties = (("A","B",6),)
        literal = []
        for q in permutations(range(n)):
            out = decode(q,ciphertext,k,updates)
            if all(len(row) == 6 for row in out.values()) and shaped(out,ties):
                literal.append(q)
        engine = Recovery(ciphertext,k,updates,ties)
        found = list(engine.search(20_000,20,enumerate_decks=True))
        assert not engine.stopped and sorted(found) == literal
        results.append(dict(seed=115520+i,ciphertext=ciphertext,width=k,updates=updates,ties=ties,
                            keys=[list(q) for q in literal],diagnostics=engine.diagnostics()))
    assert any(not row["keys"] for row in results)
    print("tiny",[len(row["keys"]) for row in results],flush=True)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case",choices=("tiny","0","1"))
    case = parser.parse_args().case
    raw = json.loads(CORPUS.read_bytes())
    lengths = {p:len(raw["full"][p]) for p in raw["names"]}
    assert sum(lengths.values()) == 1036
    paths = (CORPUS,Path(__file__),HERE/"solver.py",HERE/"PLAN.md",
             HERE.parent/"right_update_trigger_screen/run.py")
    hashes = {str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths}
    if case == "tiny":
        receipt = dict(tiny=tiny(),hashes=hashes)
    else:
        index = int(case)
        key,updates,tapes,ciphertext = control(index,lengths)
        fit = {n:ciphertext[n] for n in TRAIN}
        assert set(c for row in fit.values() for c in row) == set(range(P))
        supplied = Recovery(fit,WIDTH,updates,TIES)
        oracle = next(supplied.search(150_000,120,hinted(supplied,tapes)),None)
        assert oracle == key
        engine = Recovery(fit,WIDTH,updates,TIES)
        print("plant",index,"training",sum(map(len,fit.values())),"oracle",supplied.diagnostics(),flush=True)
        start = monotonic()
        candidate = next(engine.search(150_000,120),None)
        measured = monotonic()-start
        summary = None
        if candidate is not None:
            predicted = decode(candidate,ciphertext,WIDTH,updates)
            assert all(predicted[p] and len(predicted[p]) == len(tapes[p]) for p in TRAIN)
            assert shaped(predicted,TIES)
            summary = dict(chart=candidate,chart_sha256=sha(bytes(candidate)),
                           correct_slots=sum(a==b for a,b in zip(candidate,key,strict=True)),
                           reserve={p:[len(predicted[p]),sum(a==b for a,b in zip(predicted[p],tapes[p]))]
                                    for p in RESERVE})
        gate = candidate == key and all(summary["reserve"][p] == [len(tapes[p])]*2 for p in RESERVE)
        print("done",index,engine.diagnostics(),measured,summary,flush=True)
        receipt = dict(case=index,key=key,updates=updates,ciphertext=ciphertext,tapes=tapes,
                       fit=TRAIN,reserve=RESERVE,ties=TIES,training_cells=sum(map(len,fit.values())),
                       supplied=supplied.diagnostics(),blind=engine.diagnostics(),seconds=measured,
                       fit_result=summary,passes=gate,hashes=hashes)
    (HERE/f"{case}.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
