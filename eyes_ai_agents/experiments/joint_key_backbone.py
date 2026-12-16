"""Equality backbone conditional on N1379's fixed nine class tapes."""
import hashlib
import json
from pathlib import Path
from ortools.sat.python import cp_model

here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
key=here/"faro_mirrors/joint_key.json"
relations=here.parent/"data/relations.json"
rows=json.loads(src.read_bytes())["full"]
w=json.loads(key.read_bytes())["witness"]
initial=w["initial"];special=set(w["special"])
assert w["d"]==2 and not w["pivot"]
def decode(deck):
    text={};bits={}
    for n,r in rows.items():
        d=deck.copy();text[n]=[];bits[n]=[]
        for x in r[1:]:
            h=d.index(x);text[n].append(h)
            b=h in special;bits[n].append(b)
            if b:d[0],d[2]=d[2],d[0]
            d=d[1:]+d[:1]
    return text,bits
truth,tape=decode(initial)
domains=[set(range(83)) for _ in initial]
maps={};cells={}
for n,row in rows.items():
    # Independently track positions of original tokens by forward slot map.
    where=list(range(83))
    for t,(x,b) in enumerate(zip(row[1:],tape[n]),1):
        maps[n,t]=where;cells[n,t]=x
        domains[x]&={i for i,h in enumerate(where) if (h in special)==b}
        where=[((2 if h==0 else 0 if h==2 else h)-1)%83 if b else (h-1)%83 for h in where]
truepos=[initial.index(x) for x in range(83)]
assert all(truepos[x] in domains[x] for x in range(83))
witnesses={}
def replay(pos):
    d=[-1]*83
    for x,s in enumerate(pos):d[s]=x
    assert sorted(d)==list(range(83))
    out,b=decode(d)
    assert b==tape
    digest=hashlib.sha256(bytes(d)).hexdigest()
    witnesses[digest]=d
    return out,digest
def match(pins):
    seenpos=set(pins.values())
    if len(seenpos)!=len(pins):return None
    owner={s:x for x,s in pins.items()}
    def place(x,seen):
        for s in sorted(domains[x]-seenpos):
            if s in seen:continue
            seen.add(s)
            if s not in owner or place(owner[s],seen):
                owner[s]=x;return True
        return False
    for x in sorted(range(83),key=lambda x:len(domains[x])):
        if x not in pins and not place(x,set()):return None
    found=[0]*83
    for s,x in owner.items():found[x]=s
    return found
def possibilities(a,b):
    x,y=cells[a],cells[b];ma,mb=maps[a],maps[b]
    actual=ma[truepos[x]]==mb[truepos[y]]
    for s in sorted(domains[x]):
        for t in (sorted(domains[y]) if x!=y else [s]):
            if x!=y and s==t:continue
            if (ma[s]==mb[t])==actual:continue
            found=match({x:s,y:t})
            if found is not None:
                text,digest=replay(found)
                assert (text[a[0]][a[1]-1]==text[b[0]][b[1]-1])!=actual
                return "variable",digest
    return ("equal" if actual else "different"),None
def optimize(pairs,maximize):
    m=cp_model.CpModel()
    root=[m.new_int_var_from_domain(cp_model.Domain.from_values(sorted(d)),f"r{x}") for x,d in enumerate(domains)]
    m.add_all_different(root)
    flags=[]
    for a,b in pairs:
        hs=[]
        for cell in (a,b):
            x=cells[cell];mp=maps[cell]
            h=m.new_int_var_from_domain(cp_model.Domain.from_values(sorted({mp[s] for s in domains[x]})),"head")
            m.add_allowed_assignments([root[x],h],[(s,mp[s]) for s in sorted(domains[x])])
            hs.append(h)
        diff=m.new_bool_var("diff")
        m.add(hs[0]!=hs[1]).only_enforce_if(diff)
        m.add(hs[0]==hs[1]).only_enforce_if(~diff)
        flags.append(diff)
    for x,s in enumerate(truepos):m.add_hint(root[x],s)
    if maximize:m.maximize(sum(flags))
    else:m.minimize(sum(flags))
    sol=cp_model.CpSolver()
    sol.parameters.num_search_workers=16;sol.parameters.max_time_in_seconds=30
    status=sol.solve(m)
    result=dict(status=sol.status_name(status),bound=sol.best_objective_bound)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        out,digest=replay([sol.value(v) for v in root])
        val=sum(out[a[0]][a[1]-1]!=out[b[0]][b[1]-1] for a,b in pairs)
        assert val==int(sol.objective_value)
        result.update(value=val,witness=digest)
    return result
if __name__=="__main__":
    windows=[["E1",1,"W1",1,49],["E4",1,"E5",1,42]]
    for a,s,b,t,k in json.loads(relations.read_bytes())["windows"]:
        if not any(n==a and o==b and z-s0==t-s and s0<=s and s+k<=s0+l for n,s0,o,z,l in windows):
            windows.append([a,s,b,t,k])
    report=[]
    for j,(a,s,b,t,k) in enumerate(windows):
        pairs=[((a,s+i),(b,t+i)) for i in range(k)]
        states=[possibilities(x,y) for x,y in pairs]
        rec=dict(window=windows[j],states=states,observed_differences=sum(truth[a][s+i-1]!=truth[b][t+i-1] for i in range(k)))
        if j<2:rec.update(minimum=optimize(pairs,False),maximum=optimize(pairs,True))
        report.append(rec)
        print(windows[j],{v:sum(r[0]==v for r in states) for v in ("equal","different","variable")},rec.get("minimum"),rec.get("maximum"),flush=True)
    (here/"joint_key_backbone.json").write_text(json.dumps(dict(windows=report,roots=witnesses,
        coords="all nine raw1 shared body reset; comparison positions raw0 header-inclusive; conditional on fitted full tapes",
        tape_sha256=hashlib.sha256(bytes(b for tape1 in tape.values() for b in tape1)).hexdigest(),
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,key,relations,Path(__file__))}),separators=(",",":")))
