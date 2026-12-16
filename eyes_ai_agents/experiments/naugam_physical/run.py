"""Exact shared swap chronology with co-rotating card positions."""
from collections import defaultdict
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
from time import perf_counter

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARAM=(83,33,8,41)


def simulate(deck,inputs,d,s):
    a=deck.copy()
    out=[]
    for i in inputs:
        out.append(a[i])
        j=(i+d)%len(a)
        a[i],a[j]=a[j],a[i]
        if s:
            a=a[-s:]+a[:-s]
    return out


def decode(deck,seq,d,s,k):
    # Independent forward mapping of card to slot, with an
    # accumulated frame rotation instead of slicing the deck.
    p=len(deck)
    slots={card:j for j,card in enumerate(deck)}
    inverse=deck.copy()
    word=[]
    for t,card in enumerate(seq):
        a=slots[card]
        i=(a+t*s)%p
        if i>=k:
            return word
        word.append(i)
        b=(a+d)%p
        other=inverse[b]
        slots[card],slots[other]=b,a
        inverse[a],inverse[b]=other,card
    return word


def candidates(seq,p,d,s,k):
    """Exact per-card paths allowing independent moves, for domain pruning."""
    occurrences=defaultdict(list)
    for t,x in enumerate(seq):
        occurrences[x].append(t)
    active=[{(i-t*s)%p for i in range(k)} for t in range(len(seq))]
    pairs=[{(i+d)%p for i in r} for r in active]
    paths={}
    for x,times in occurrences.items():
        emission=set(times)
        before=[set() for _ in range(times[-1]+1)]
        before[0]=set(range(p))
        # Forward pass in co-rotating coordinates.
        for t in range(times[-1]+1):
            now=before[t]
            if t in emission:
                now.intersection_update(active[t])
                if t+1<len(before):
                    before[t+1]={(a+d)%p for a in now}
            elif t+1<len(before):
                before[t+1]=now | {(a-d)%p for a in now&pairs[t]}
        # Backward pass intersects domains with a path to the last read.
        for t in range(times[-1]-1,-1,-1):
            later=before[t+1]
            if t in emission:
                before[t].intersection_update({(a-d)%p for a in later})
            else:
                before[t].intersection_update(later | ({(a+d)%p for a in later}&pairs[t]))
        paths[x]=before
    return paths


def solve(rows,ties,param,seconds):
    p,d,s,k=param
    model=cp_model.CpModel()
    def pos(name,domain):
        return model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(domain)),name)
    limits={n:candidates(a,p,d,s,k) for n,a in rows.items()}
    initial=[set(range(p)) for _ in range(p)]
    for paths in limits.values():
        for x,domain in paths.items():
            initial[x].intersection_update(domain[0])
    if any(not z for z in initial):
        return dict(status="DOMAIN_INFEASIBLE")
    start=[pos(f"initial_{x}",z) for x,z in enumerate(initial)]
    model.add_all_different(start)
    head={}
    for n,seq in rows.items():
        limits_n=limits[n]
        if any(not z for path in limits_n.values() for z in path):
            return dict(status="DOMAIN_INFEASIBLE")
        paths={x:[start[x]]+[pos(f"{n}_{x}_{t}",z) for t,z in enumerate(path[1:],1)]
               for x,path in limits_n.items()}
        for t,x in enumerate(seq):
            a=paths[x][t]
            possible=limits_n[x][t] if t else initial[x]
            destinations={(i+d)%p for i in possible}
            b=pos(f"{n}_partner_{t}",destinations)
            h=pos(f"{n}_head_{t}",{(i+t*s)%p for i in possible})
            assert all(0<=i<k for i in ((a+t*s)%p for a in possible))
            model.add_allowed_assignments([a,b,h],
                [(i,(i+d)%p,(i+t*s)%p) for i in sorted(possible)])
            head[n,t]=h
            for y,track in paths.items():
                if t+1>=len(track):
                    continue
                if x==y:
                    model.add(track[t+1]==b)
                    continue
                before,after=track[t:t+2]
                domain=limits_n[y][t] if t else initial[y]
                if not (domain&destinations):
                    model.add(after==before)
                    continue
                touch=model.new_bool_var(f"{n}_touch_{y}_{t}")
                model.add(before==b).only_enforce_if(touch)
                model.add(before!=b).only_enforce_if(touch.Not())
                model.add(after==a).only_enforce_if(touch)
                model.add(after==before).only_enforce_if(touch.Not())
    for a,b in ties:
        model.add(head[a]==head[b])
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=2
    solver.parameters.max_time_in_seconds=seconds
    state=solver.solve(model)
    out=dict(status=solver.status_name(state),seconds=solver.wall_time,
             conflicts=solver.num_conflicts,branches=solver.num_branches,
             variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if state in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        key=[None]*p
        for x,v in enumerate(start):
            key[solver.value(v)]=x
        words={n:[solver.value(head[n,t]) for t in range(len(a))] for n,a in rows.items()}
        assert all(simulate(key,words[n],d,s)==a and decode(key,a,d,s,k)==words[n]
                   for n,a in rows.items())
        assert all(words[n][a]==words[m][b] for (n,a),(m,b) in ties)
        out.update(deck=key,words=words)
    return out


def tiny():
    param=(5,1,1,2)
    truth=(0,1,0,1,1,0,1)
    sample=simulate([3,0,4,1,2],truth,1,1)
    for seq in (sample,[0]*7,[0,1,2,0,4,3,2]):
        brute=any(len(decode(list(key),seq,1,1,2))==len(seq) for key in permutations(range(5)))
        result=solve({"tiny":seq},[],param,5)
        assert result["status"]!="UNKNOWN"
        assert ("deck" in result)==brute


def reserve(result,rows,calibration,param):
    if "deck" not in result:
        return
    p,d,s,k=param
    result["reserve"]={}
    for n,seq in rows.items():
        word=decode(result["deck"],seq,d,s,k)
        assert word[:len(calibration[n])]==result["words"][n]
        result["reserve"][n]=dict(training=len(calibration[n]),
                                  accepted=len(word)-len(calibration[n]),
                                  size=len(seq)-len(calibration[n]),
                                  first_failure=None if len(word)==len(seq) else len(word))
        assert simulate(result["deck"],word,d,s)==seq[:len(word)]


def main():
    import sys
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    tiny()
    mode=sys.argv[1]
    ties=[]
    if mode=="plant":
        rng=Random(50183)
        key=rng.sample(range(83),83)
        word={n:rng.choices(range(41),k=48) for n in ("A","B","C")}
        full={n:simulate(key,w,33,8) for n,w in word.items()}
        calibration={n:a[:32] for n,a in full.items()}
    elif mode.startswith("raw"):
        start=int(mode[-1])
        full={n:a[start:] for n,a in rows.items()}
        calibration={n:a[start:2*len(a)//3] for n,a in rows.items()}
    else:
        full=calibration={"W1":rows["W1"][40:96]}
        skip=[] if mode=="all26" else [int(mode[-2:]),int(mode[-2:])+1]
        ties=[(("W1",i),("W1",i+30)) for i in range(26) if i not in skip]
    begin=perf_counter()
    result=solve(calibration,ties,PARAM,45)
    reserve(result,full,calibration,PARAM)
    result.update(mode=mode,parameters=PARAM,seconds_total=perf_counter()-begin,
                  calibration=calibration,ties=ties)
    if mode=="plant":
        result.update(plant_deck=key,plant_words=word,plant_full=full)
    paths=(source,HERE/"PLAN.md",Path(__file__))
    result["hashes"]={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/(mode+".json")).write_text(json.dumps(result,indent=2)+"\n")
    print(mode,result["status"],result.get("seconds"),result.get("reserve"),flush=True)


if __name__=="__main__":
    main()
