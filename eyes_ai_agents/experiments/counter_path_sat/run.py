"""Exact shared-root search along the stationary swap path."""

from dataclasses import dataclass,field
from hashlib import sha256
import json
from pathlib import Path
import random
import time

from ortools.sat.python import cp_model


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/"data/corpus.json"
P=83
D,S,K=33,8,41
SECONDS=120
WORKERS=16
FULL=(1<<P)-1


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def geometry():
    a=set(range(K))
    b={(x-S)%P for x in a}
    edges=a|{(x-D)%P for x in b}
    assert len(edges)==2*K==P-1
    missing,=set(range(P))-edges
    coordinate=[(missing+D*(i+1))%P for i in range(P)]
    inverse={slot:j for j,slot in enumerate(coordinate)}
    options=[[inverse[x] for x in group] for group in (a,b)]
    assert max(options[0])<P-1 and min(options[1])>0
    return coordinate,inverse,[sum(1<<x for x in group) for group in options]


COORDINATE,INVERSE,HEADS=geometry()


def move_mask(x,difference):
    return x<<1 & FULL if difference>0 else x>>1


def bits(mask):
    return [i for i in range(P) if mask>>i&1]


@dataclass
class Node:
    depth: int
    out: dict=field(default_factory=dict)
    domains: dict=field(default_factory=dict)
    position: dict=field(default_factory=dict)


def tree(rows):
    nodes=[Node(0)]
    for row in rows:
        i=0
        for eye in row:
            n=nodes[i]
            if eye not in n.out:
                n.out[eye]=len(nodes)
                nodes.append(Node(n.depth+1))
            i=n.out[eye]
    for parent in reversed(nodes):
        for emitted,j in parent.out.items():
            child=nodes[j]
            h=HEADS[parent.depth%2]
            sigma=1 if parent.depth%2==0 else -1
            for x in child.domains.keys()|{emitted}:
                possible=child.domains.get(x,FULL)
                if x==emitted:
                    allowed=move_mask(possible,-sigma)&h
                else:
                    allowed=possible|move_mask(possible&h,sigma)
                parent.domains[x]=parent.domains.get(x,FULL)&allowed
    for parent in nodes:
        for emitted,j in parent.out.items():
            child=nodes[j]
            sigma=1 if parent.depth%2==0 else -1
            heads=HEADS[parent.depth%2]&parent.domains[emitted]
            for x,possible in child.domains.items():
                before=parent.domains[x]
                if x==emitted:
                    child.domains[x]=possible&move_mask(heads,sigma)
                else:
                    child.domains[x]=possible&(before|(heads&move_mask(before,-sigma)))
    return nodes


def encode(rows,forced=None):
    nodes=tree(rows)
    model=cp_model.CpModel()
    nodes[0].domains={x:nodes[0].domains.get(x,FULL) for x in range(P)}
    for i,node in enumerate(nodes):
        for x,mask in node.domains.items():
            if mask==0:
                model.add_bool_or([])
                node.position[x]=model.new_int_var(0,0,f"empty_{i}_{x}")
            else:
                node.position[x]=model.new_int_var_from_domain(cp_model.Domain.from_values(bits(mask)),f"p_{i}_{x}")
    root=nodes[0].position
    model.add_all_different(list(root.values()))
    if forced is not None:
        for i,x in enumerate(forced):
            model.add(root[x]==INVERSE[i])
    for parent in nodes:
        sigma=1 if parent.depth%2==0 else -1
        legal=cp_model.Domain.from_values(bits(HEADS[parent.depth%2]))
        for emitted,j in parent.out.items():
            child=nodes[j]
            head=parent.position[emitted]
            model.add_linear_expression_in_domain(head,legal)
            touched=[]
            for x,next_pos in child.position.items():
                previous=parent.position[x]
                if x==emitted:
                    model.add(next_pos==previous+sigma)
                else:
                    active=model.new_bool_var(f"touch_{j}_{x}")
                    model.add(previous==head+sigma).only_enforce_if(active)
                    model.add(previous!=head+sigma).only_enforce_if(~active)
                    model.add(next_pos==previous-sigma*active)
                    touched.append(active)
            if len(touched)>1:
                model.add_at_most_one(touched)
    return model,root,len(nodes)


def frame_update(deck,i,t):
    sign=1 if t%2==0 else -1
    partner=(i+sign*D)%P
    deck[i],deck[partner]=deck[partner],deck[i]
    s=(sign*S)%P
    return deck[-s:]+deck[:-s] if s else deck


def decode(row,root):
    deck=root[:]
    inputs=[]
    for t,x in enumerate(row):
        h=deck.index(x)
        if h>=K:
            return None
        inputs.append(h)
        deck=frame_update(deck,h,t)
    return inputs


def plant(lengths,seed,cut):
    rng=random.Random(seed)
    root=rng.sample(range(P),P)
    rows,inputs=[],[]
    for n in lengths:
        word=[rng.randrange(K) for _ in range(n-cut)]
        deck=root[:]
        out=[]
        for t,h in enumerate(word):
            out.append(deck[h])
            deck=frame_update(deck,h,t)
        assert all(a!=b for a,b in zip(out,out[1:]))
        assert decode(out,root)==word
        rows.append(out)
        inputs.append(word)
    return dict(seed=seed,cut=cut,root=root,rows=rows,inputs=inputs,
                coverage=len({c for row in rows[:7] for c in row}))


def solve(rows,name,budget,known=None):
    begin=time.monotonic()
    model,root,nodes=encode(rows,known)
    assert not model.validate()
    assembly=time.monotonic()-begin
    solver=cp_model.CpSolver()
    solver.parameters.num_workers=WORKERS
    solver.parameters.max_time_in_seconds=budget
    solver.parameters.random_seed=112400
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    path=HERE/f"{name}.log"
    active=[]
    with path.open("w",encoding="utf-8",newline="\n") as f:
        def capture(line):
            f.write(line)
            if "Starting search at" in line:
                text=line.strip()
                active.append(text)
                f.flush()
                print(name,text,flush=True)
        solver.log_callback=capture
        print(name,len(model.proto.variables),len(model.proto.constraints),flush=True)
        value=solver.solve(model)
    result=dict(status=solver.status_name(value),seconds=solver.wall_time,assembly=assembly,
                branches=solver.num_branches,conflicts=solver.num_conflicts,
                active=active,nodes=nodes,vars=len(model.proto.variables),
                constraints=len(model.proto.constraints),log_sha256=sha(path))
    if value in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        key=[-1]*P
        for x,v in root.items():
            key[COORDINATE[solver.value(v)]]=x
        assert sorted(key)==list(range(P))
        decoded=[decode(row,key) for row in rows]
        assert all(w is not None for w in decoded)
        result.update(root=key,train_decoded=decoded)
    print(name,result["status"],result["branches"],result["seconds"],flush=True)
    return result


def main():
    data=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,data))==1036 and all(len({x for r in data for x in r[c:]})==P for c in (0,1))
    lengths=list(map(len,data))
    controls=[plant(lengths,112401,0),plant(lengths,112402,1)]
    result=dict(corpus_sha256=sha(CORPUS),source_sha256=sha(Path(__file__)),key=[D,S,K],
                model="common phase zero, unrestricted shared root",workers=WORKERS,seconds=SECONDS,
                controls=controls,targets={},coordinates="zero-based header-inclusive")
    for p in controls:
        tag=str(p["seed"])
        known=solve(p["rows"][:7],f"{tag}_known",15,p["root"])
        assert known.get("root")==p["root"]
        p["known"]=known
        p["fit"]=solve(p["rows"][:7],tag,SECONDS)
        candidate=p["fit"].get("root")
        p["exact_recovery"]=candidate==p["root"]
        p["reserve"]=sum(len(row) for row in p["rows"][-2:]) if p["exact_recovery"] and [
            decode(row,candidate) for row in p["rows"][-2:]]==p["inputs"][-2:] else 0
        (HERE/"partial.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")
    result["gate"]=all(p["exact_recovery"] and p["reserve"] for p in controls)
    if result["gate"]:
        for cut in (0,1):
            result["targets"][cut]=solve([r[cut:] for r in data],f"eyes_{cut}",SECONDS)
    (HERE/"result.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
