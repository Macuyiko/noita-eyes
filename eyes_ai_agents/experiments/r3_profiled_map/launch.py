"""Run frozen starts on the two physical R3 controls."""

import itertools
import json
import random
import sys
from pathlib import Path
from time import monotonic

import numba
import numpy as np

from native import evaluate, search


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRANSPORT = HERE.parent/"r3_schedule_transport"
sys.path.insert(0,str(TRANSPORT))
from main import CORPUS, digest, propagate, tape_tree


FULL = (1<<83)-1
RESERVE = (7,8)
STEPS = 60_000


def boolean_grid(regions):
    return np.array([[bool(regions.get(c,FULL)>>j&1) for j in range(83)] for c in range(83)])


def pack(rows,tapes):
    data = np.array(list(itertools.chain.from_iterable(row[1:] for row in rows)),dtype=np.int16)
    flags = np.array([h==0 for h in itertools.chain.from_iterable(tapes)],dtype=np.bool_)
    stops = np.cumsum([len(row)-1 for row in rows]).astype(np.int32)
    demand = np.bincount(data,weights=np.where(flags,4,1),minlength=83).astype(np.int32)
    return data,flags,stops,demand


def random_map(allowed,rng):
    options = [rng.sample(list(map(int,np.flatnonzero(row))),int(row.sum())) for row in allowed]
    selected = {}
    labels = rng.sample(list(range(len(allowed))),len(allowed))
    for i in labels:
        seen = set()

        def extend(row):
            for slot in options[row]:
                if slot in seen:
                    continue
                seen.add(slot)
                if slot not in selected or extend(selected[slot]):
                    selected[slot] = row
                    return True
            return False

        assert extend(i)
    inverse = {x:y for y,x in selected.items()}
    return [inverse[c] for c in range(len(allowed))]


def damaged(gamma,allowed,rng,count):
    state = gamma.copy()
    options = list(range(1,len(gamma)))
    for _ in range(count):
        feasible = [(i,j) for x,i in enumerate(options) for j in options[x+1:] if allowed[i,state[j]] and allowed[j,state[i]]]
        i,j = rng.choice(feasible)
        state[i],state[j] = state[j],state[i]
        options.remove(i)
        options.remove(j)
    return state


def replay(rows,root,inverse,k,s):
    n = len(root)
    result = []
    for row in rows:
        positions = [root.index(c) for c in range(n)]
        tape = []
        for c in row[1:]:
            head = positions[c]
            if head>=k:
                break
            tape.append(head)
            positions = [(x-s)%n if head else inverse[x] for x in positions]
        result.append(tape)
    return result


def fixture(case,f):
    n,k,s = 83,f["k"],f["s"]
    rows,tapes = f["rows"],f["tapes"]
    train = [i for i in range(len(rows)) if i not in RESERVE]
    hold = list(RESERVE)
    train_rows = [rows[i] for i in train]
    train_tapes = [tapes[i] for i in train]
    cards,flags,ends,demand = pack(train_rows,train_tapes)
    assert sum(len(row)-1 for row in train_rows)==795 and sum(len(rows[i])-1 for i in hold)==232
    gamma = [f["g"].index(i) for i in range(n)]
    allowed = propagate(train_rows,tape_tree(train_tapes),n,k,s,1<<gamma[0])
    assert allowed["status"] in {"retained","cap"}
    qdom,gdom = (boolean_grid(allowed[x]) for x in ("root","gamma"))
    assert all(gdom[i,j] for i,j in enumerate(gamma))
    assert all(qdom[c,f["root"].index(c)] for c in range(n))
    inputs = (cards,flags,ends,k,s)
    baseline = int(evaluate(*inputs,np.array(gamma,np.int32),demand,qdom)[0])
    assert baseline == 0
    seeds = np.array([117600+case*100+i for i in range(8)],np.int32)
    kinds = ["random"]*4+["swap4","swap8","swap12","swap16"]
    starts = []
    for i,seed in enumerate(seeds):
        rng = random.Random(int(seed))
        starts.append(random_map(gdom,rng) if i<4 else damaged(gamma,gdom,rng,4*(i-3)))
    t = monotonic()
    ini,best,gs,qs,counters = search(*inputs,demand,qdom,gdom,np.array(starts,np.int32),seeds,STEPS)
    seconds = monotonic()-t
    print("fixture",case,"seconds",round(seconds,3),"starts",ini.tolist(),"best",best.tolist(),flush=True)
    outcomes = []
    for i,(v,w,g,q,counts) in enumerate(zip(ini,best,gs,qs,counters,strict=True)):
        chosen = g.tolist()
        row = dict(start_kind=kinds[i],seed=int(seeds[i]),gamma_start=starts[i],initial=int(v),
                   minimum=int(w),gamma=chosen,map_correct=sum(a==b for a,b in zip(chosen,gamma,strict=True)),
                   proposals=int(counts[0]),scored=int(counts[1]),accepted=int(counts[2]),root=None)
        if not w:
            root = q.tolist()
            assert sorted(root)==list(range(n)) and sorted(chosen)==list(range(n))
            decoded = replay(rows,root,chosen,k,s)
            assert all(len(decoded[j])==len(rows[j])-1 for j in train)
            assert all(all((x==0)==(y==0) for x,y in zip(decoded[j],tapes[j],strict=True)) for j in train)
            row.update(root=root,root_correct=sum(a==b for a,b in zip(root,f["root"],strict=True)),
                       reserve_decoded=[decoded[j] for j in hold],
                       reserve_prefix=[len(decoded[j]) for j in hold],
                       reserve_correct=sum(x==y for j in hold for x,y in zip(decoded[j],tapes[j])))
        outcomes.append(row)
    return dict(training=train,reserve=hold,root_domains=allowed["root"],map_domains=allowed["gamma"],
                domain_status=allowed["status"],seconds=seconds,true_score=baseline,starts=outcomes)


def main():
    corpus = json.loads(CORPUS.read_bytes())
    assert sum(map(len,corpus["full"].values()))==1036
    numba.set_num_threads(12)
    prior = TRANSPORT/"result.json"
    controls = json.loads(prior.read_bytes())["controls"][:2]
    data = [fixture(i,f) for i,f in enumerate(controls)]
    paths = (CORPUS,prior,Path(__file__),HERE/"native.py",HERE/"PLAN.md",TRANSPORT/"main.py")
    payload = dict(cases=data,numba=numba.__version__,numpy=np.__version__,train_scope="engine0..6",
                   hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
