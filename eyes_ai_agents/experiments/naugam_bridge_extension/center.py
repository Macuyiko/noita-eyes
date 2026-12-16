"""Recover a common center deck from forward and reverse card histories."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

from run import HERE, ROOT, Bridge, decode, turn

previous=ROOT/"experiments/naugam_physical/run.py"
spec=spec_from_file_location("physical_one_sided",previous)
source_model=module_from_spec(spec)
spec.loader.exec_module(source_model)
candidates=source_model.candidates
P,D,S,K=83,33,8,41
CENTER=40


def exact(w,ties,hint):
    words=[w[:CENTER][::-1],w[CENTER:]]
    changes=[(-D,-S),(D,S)]
    shift=[D+S,0]
    model=cp_model.CpModel()
    def pos(name,domain):
        return model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(domain)),name)
    present=sorted(set(w))
    domain={x:set(range(P)) for x in present}
    possible=[candidates(seq,P,d,s,K) for seq,(d,s) in zip(words,changes,strict=True)]
    for index,paths in enumerate(possible):
        for x,path in paths.items():
            domain[x]&={(j+shift[index])%P for j in path[0]}
    if any(not p for p in domain.values()):
        return dict(status="DOMAIN_INFEASIBLE")
    center={x:pos(f"card_{x}",a) for x,a in domain.items()}
    model.add_all_different(list(center.values()))
    if hint is not None:
        for x,a in center.items():
            j=hint.index(x)
            if j in domain[x]:
                model.add_hint(a,j)
    heads=[]
    for n,(seq,(d,s),options) in enumerate(zip(words,changes,possible,strict=True)):
        if any(not a for path in options.values() for a in path):
            return dict(status="DOMAIN_INFEASIBLE")
        tracks={}
        for x,path in options.items():
            first=center[x]
            if shift[n]:
                domain0={(j-shift[n])%P for j in domain[x]}
                first=pos(f"reverse_{x}_0",domain0)
                model.add_allowed_assignments([center[x],first],
                    [(j,(j-shift[n])%P) for j in sorted(domain[x])])
            else:
                domain0=domain[x]
            track=[first]+[pos(f"p{n}_{x}_{i}",a) for i,a in enumerate(path[1:],1)]
            tracks[x]=(track,[domain0,*path[1:]])
        side=[]
        for t,x in enumerate(seq):
            px,dx=tracks[x]
            source=px[t]
            pool=dx[t]
            partners={(a+d)%P for a in pool}
            target=pos(f"partner_{n}_{t}",partners)
            head=pos(f"head_{n}_{t}",{(a+t*s)%P for a in pool})
            assert all((a+t*s)%P<K for a in pool)
            model.add_allowed_assignments([source,target,head],
                [(a,(a+d)%P,(a+t*s)%P) for a in sorted(pool)])
            side.append(head)
            for y,(path,domain_y) in tracks.items():
                if len(path)<=t+1:
                    continue
                if y==x:
                    model.add(path[t+1]==target)
                elif not domain_y[t]&partners:
                    model.add(path[t+1]==path[t])
                else:
                    touches=model.new_bool_var(f"touch_{n}_{y}_{t}")
                    model.add(path[t]==target).only_enforce_if(touches)
                    model.add(path[t]!=target).only_enforce_if(touches.Not())
                    model.add(path[t+1]==source).only_enforce_if(touches)
                    model.add(path[t+1]==path[t]).only_enforce_if(touches.Not())
        heads.append(side)
    for a,b in ties:
        model.add(heads[1][a-CENTER]==heads[1][b-CENTER])
    if hint is not None:
        a=hint.copy()
        for t,x in enumerate(words[1]):
            h=a.index(x)
            if h>=K:
                break
            if h in model.proto.variables[heads[1][t].index].domain:
                model.add_hint(heads[1][t],h)
            a,_=turn(a,h,D,S)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=2
    solver.parameters.max_time_in_seconds=75
    solver.parameters.repair_hint=hint is not None
    solver.parameters.hint_conflict_limit=5000
    result=solver.solve(model)
    out=dict(status=solver.status_name(result),seconds=solver.wall_time,
             branches=solver.num_branches,conflicts=solver.num_conflicts,
             variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if result in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        center_deck=[None]*P
        for x,a in center.items():
            center_deck[solver.value(a)]=x
        spare=iter(x for x in range(P) if x not in center)
        center_deck=[next(spare) if x is None else x for x in center_deck]
        right=[solver.value(h) for h in heads[1]]
        bridge=Bridge(w,CENTER,len(w),center_deck,right,D,S,K)
        initial,decoded=bridge.replay(CENTER,0,center_deck)
        assert all(decoded[a]==decoded[b] for a,b in ties)
        # Verify the independent decoder's inverse heads against the model.
        assert decoded[:CENTER][::-1]==[solver.value(h) for h in heads[0]]
        out.update(center=center_deck,initial=initial,word=decoded)
    return out


def plant():
    rng=Random(50283)
    deck=rng.sample(range(P),P)
    word=rng.choices(range(K),k=103)
    word[70:96]=word[40:66]
    output=[]
    for h in word:
        deck,x=turn(deck,h,D,S)
        output.append(x)
    return output


def main():
    data=ROOT/"data/corpus.json"
    rows=json.loads(data.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    mode=sys.argv[1]
    inputs=[data,HERE/"CENTER_PLAN.md",HERE/"run.py",previous,Path(__file__)]
    if mode=="plant":
        w=plant()
        skip=[]
        hint=None
    else:
        w=rows["W1"]
        path=HERE/"result.json"
        case=json.loads(path.read_bytes())["results"][mode]
        assert case["status"]=="COMPLETE"
        pair=case["best"][-1]
        hint=next(r["entry"] for r in case["calls"] if (r["left"],r["right"])==tuple(pair))
        inputs.append(path)
        skip=[] if mode=="all26" else [int(mode[-2:]),int(mode[-2:])+1]
    ties=[(40+i,70+i) for i in range(26) if i not in skip]
    result=exact(w,ties,hint)
    result["ties"]=ties
    if mode!="plant" and "initial" in result:
        result["frozen_common_reset"]={n:len(decode(result["initial"],r,D,S,K))
                                      for n,r in rows.items()}
    result["hashes"]={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in inputs}
    (HERE/("center_"+mode+".json")).write_text(json.dumps(result,indent=2)+"\n")
    print(mode,result["status"],result.get("seconds"),result.get("frozen_common_reset"),flush=True)


if __name__=="__main__":
    main()
