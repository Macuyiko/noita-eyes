"""Run longer exact local repair from deeper privileged perturbations."""

import json
import random
from pathlib import Path
from time import monotonic

import numba
import numpy as np
from numba import njit,prange

from launch import HERE,ROOT,TRANSPORT,boolean_grid,damaged,digest,pack,replay
from native import evaluate
from repair import scan_cycles,scan_swaps


@njit(parallel=True)
def calibrate(cards,flags,ends,k,s,demand,admitted,allowed,starts):
    states = starts.copy()
    roots = np.full_like(starts,-1)
    counts = np.zeros((len(starts),5),np.int32)
    receipts = np.full((len(starts),51),-1,np.int32)
    for i in prange(len(starts)):
        state = states[i]
        v,_,_,_ = evaluate(cards,flags,ends,k,s,state,demand,admitted)
        receipts[i,0] = v
        turn = 1
        while v>0:
            if counts[i,0]==48:
                counts[i,4] = 1
                break
            loss,a,b,checks = scan_swaps(cards,flags,ends,k,s,demand,admitted,allowed,state,v)
            counts[i,0] += 1
            counts[i,2] += checks
            if a>=0:
                state[a],state[b] = state[b],state[a]
            else:
                if counts[i,1]==2:
                    counts[i,4] = 2
                    break
                loss,a,b,c,way,checks = scan_cycles(cards,flags,ends,k,s,demand,admitted,allowed,state,v)
                counts[i,1] += 1
                counts[i,3] += checks
                if a<0:
                    break
                x,y,z = state[a],state[b],state[c]
                if way==0:
                    state[a],state[b],state[c] = y,z,x
                else:
                    state[a],state[b],state[c] = z,x,y
            v = loss
            receipts[i,turn] = v
            turn += 1
        if v==0:
            _,_,_,root = evaluate(cards,flags,ends,k,s,state,demand,admitted)
            roots[i] = root
    return states,roots,counts,receipts


def main():
    refs = (HERE/"result.json",TRANSPORT/"result.json")
    search,source = (json.loads(f.read_bytes()) for f in refs)
    numba.set_num_threads(12)
    record = []
    for i,(fit,fixture) in enumerate(zip(search["cases"],source["controls"][:2],strict=True)):
        train,hold = (fit[v] for v in ("training","reserve"))
        rows,tapes,k,s = (fixture[v] for v in ("rows","tapes","k","s"))
        truth = [fixture["g"].index(z) for z in range(83)]
        qdom,gdom = (boolean_grid({int(c):m for c,m in fit[v].items()}) for v in ("root_domains","map_domains"))
        cards,flags,ends,loss = pack([rows[p] for p in train],[tapes[p] for p in train])
        depths = [d for d in (16,20,24,28,32,36) for _ in range(2)]
        seeds = [117800+i*100+j for j in range(len(depths))]
        initial = [damaged(truth,gdom,random.Random(seed),d) for seed,d in zip(seeds,depths,strict=True)]
        tick = monotonic()
        maps,roots,counters,trail = calibrate(cards,flags,ends,k,s,loss,qdom,gdom,np.array(initial,np.int32))
        checked = []
        for d,seed,g0,g,q,count,curve in zip(depths,seeds,initial,maps,roots,counters,trail,strict=True):
            kept = g.tolist()
            losses = [v for v in curve.tolist() if v>=0]
            r = dict(swaps=d,seed=seed,gamma_start=g0,gamma=kept,curve=losses,counts=count.tolist(),root=None,
                     map_correct=sum(a==b for a,b in zip(truth,kept,strict=True)))
            if losses[-1]==0:
                root = q.tolist()
                tape = replay(rows,root,kept,k,s)
                assert all(len(tape[p])==len(tapes[p]) for p in train)
                r.update(root=root,root_correct=sum(a==b for a,b in zip(root,fixture["root"],strict=True)),
                         reserve_decoded=[tape[p] for p in hold],reserve_prefix=[len(tape[p]) for p in hold],
                         reserve_correct=sum(a==b for p in hold for a,b in zip(tape[p],tapes[p])))
            checked.append(r)
        print(i,round(monotonic()-tick,2),[(r["swaps"],r["curve"][0],r["curve"][-1],r["map_correct"],
                                             r.get("reserve_correct"),r["counts"][4]) for r in checked],flush=True)
        record.append(dict(outcomes=checked))
    code = (*refs,Path(__file__),HERE/"launch.py",HERE/"native.py",HERE/"repair.py",HERE/"RADIUS_PLAN.md")
    payload = dict(cases=record,hashes={str(p.relative_to(ROOT)):digest(p) for p in code})
    (HERE/"radius.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
