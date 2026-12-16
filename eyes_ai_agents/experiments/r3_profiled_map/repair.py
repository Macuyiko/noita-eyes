"""Complete legal swap and three-cycle local search."""

import json
import random
from pathlib import Path
from time import monotonic

import numba
import numpy as np
from numba import njit,prange

from launch import HERE, ROOT, TRANSPORT, boolean_grid, damaged, digest, pack, random_map, replay
from native import evaluate


@njit
def scan_swaps(cards,flags,ends,k,s,demand,admitted,allowed,state,base):
    best,idx,places,calls = base,-1,-1,0
    for a in range(1,len(state)):
        x = state[a]
        for b in range(a+1,len(state)):
            y = state[b]
            if not (allowed[a,y] and allowed[b,x]):
                continue
            state[a],state[b] = y,x
            value,_,_,_ = evaluate(cards,flags,ends,k,s,state,demand,admitted)
            state[a],state[b] = x,y
            calls += 1
            if value<best:
                best,idx,places = value,a,b
    return best,idx,places,calls


@njit
def scan_cycles(cards,flags,ends,k,s,demand,admitted,allowed,state,base):
    best,ix,jx,kx,sense,calls = base,-1,-1,-1,-1,0
    for a in range(1,len(state)):
        x = state[a]
        for b in range(a+1,len(state)):
            y = state[b]
            for c in range(b+1,len(state)):
                z = state[c]
                if allowed[a,y] and allowed[b,z] and allowed[c,x]:
                    state[a],state[b],state[c] = y,z,x
                    value,_,_,_ = evaluate(cards,flags,ends,k,s,state,demand,admitted)
                    state[a],state[b],state[c] = x,y,z
                    calls += 1
                    if value<best:
                        best,ix,jx,kx,sense = value,a,b,c,0
                if allowed[a,z] and allowed[b,x] and allowed[c,y]:
                    state[a],state[b],state[c] = z,x,y
                    value,_,_,_ = evaluate(cards,flags,ends,k,s,state,demand,admitted)
                    state[a],state[b],state[c] = x,y,z
                    calls += 1
                    if value<best:
                        best,ix,jx,kx,sense = value,a,b,c,1
    return best,ix,jx,kx,sense,calls


@njit(parallel=True)
def climb(cards,flags,ends,k,s,demand,admitted,allowed,starts):
    states = starts.copy()
    roots = np.full_like(starts,-1)
    diagnostics = np.zeros((len(starts),5),np.int32)
    trails = np.full((len(starts),19,6),-1,np.int32)
    for i in prange(len(starts)):
        state = states[i]
        score,_,_,_ = evaluate(cards,flags,ends,k,s,state,demand,admitted)
        trails[i,0,0] = score
        turn = 1
        while score>0:
            if diagnostics[i,0]==16:
                diagnostics[i,4] = 1
                break
            value,a,b,spent = scan_swaps(cards,flags,ends,k,s,demand,admitted,allowed,state,score)
            diagnostics[i,0] += 1
            diagnostics[i,2] += spent
            if a>=0:
                state[a],state[b] = state[b],state[a]
                score = value
                trails[i,turn] = (score,2,a,b,-1,-1)
                turn += 1
                continue
            if diagnostics[i,1]==2:
                diagnostics[i,4] = 2
                break
            value,a,b,c,d,spent = scan_cycles(cards,flags,ends,k,s,demand,admitted,allowed,state,score)
            diagnostics[i,1] += 1
            diagnostics[i,3] += spent
            if a<0:
                break
            x,y,z = state[a],state[b],state[c]
            if d==0:
                state[a],state[b],state[c] = y,z,x
            else:
                state[a],state[b],state[c] = z,x,y
            score = value
            trails[i,turn] = (score,3,a,b,c,d)
            turn += 1
        if score==0:
            _,_,_,root = evaluate(cards,flags,ends,k,s,state,demand,admitted)
            roots[i] = root
    return states,roots,diagnostics,trails


def main():
    paths = (HERE/"result.json",TRANSPORT/"result.json")
    data,physical = (json.loads(p.read_bytes()) for p in paths)
    numba.set_num_threads(12)
    report = []
    for i,(saved,truth) in enumerate(zip(data["cases"],physical["controls"][:2],strict=True)):
        train,hold = (saved[name] for name in ("training","reserve"))
        rows,tapes,k,s = (truth[name] for name in ("rows","tapes","k","s"))
        gamma = [truth["g"].index(j) for j in range(83)]
        qdom,gdom = (boolean_grid({int(i):value for i,value in saved[name].items()})
                     for name in ("root_domains","map_domains"))
        cards,flags,ends,demand = pack([rows[j] for j in train],[tapes[j] for j in train])
        initial = []
        categories = ("fresh swap4","fresh swap8","fresh swap12","fresh random","best exposed random")
        for j in range(4):
            rng = random.Random(117650+i*100+j)
            initial.append(damaged(gamma,gdom,rng,4*(j+1)) if j<3 else random_map(gdom,rng))
        previous = min(saved["starts"][:4],key=lambda v:v["minimum"])
        initial.append(previous["gamma"])
        before = monotonic()
        states,roots,counts,trails = climb(cards,flags,ends,k,s,demand,qdom,gdom,np.array(initial,np.int32))
        spent = monotonic()-before
        outcomes = []
        for j,(basis,g,q,stat,t) in enumerate(zip(initial,states,roots,counts,trails,strict=True)):
            gamma2 = g.tolist()
            root = q.tolist()
            steps = [v for v in t.tolist() if v[0]>=0]
            o = dict(name=categories[j],gamma_start=basis,gamma=gamma2,steps=steps,counts=stat.tolist(),root=None,
                     map_correct=sum(a==b for a,b in zip(gamma,gamma2,strict=True)))
            if steps[-1][0]==0:
                decoded = replay(rows,root,gamma2,k,s)
                assert all(len(decoded[p])==len(tapes[p]) for p in train)
                o.update(root=root,root_correct=sum(a==b for a,b in zip(root,truth["root"],strict=True)),
                         reserve_decoded=[decoded[p] for p in hold],reserve_prefix=[len(decoded[p]) for p in hold],
                         reserve_correct=sum(a==b for p in hold for a,b in zip(decoded[p],tapes[p])))
            outcomes.append(o)
        report.append(dict(seconds=spent,outcomes=outcomes))
        print(i,round(spent,2),[(v["name"],v["steps"][0][0],v["steps"][-1][0],v["map_correct"],
                                v.get("reserve_correct")) for v in outcomes],flush=True)
    deps = (*paths,Path(__file__),HERE/"native.py",HERE/"launch.py",HERE/"REPAIR_PLAN.md")
    doc = dict(cases=report,hashes={str(f.relative_to(ROOT)):digest(f) for f in deps})
    (HERE/"repair.json").write_text(json.dumps(doc,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
