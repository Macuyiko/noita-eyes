"""Third-panel arbitrary-trigger extension of the four physical N1691 schedules."""
import json
import hashlib
import random
from collections import defaultdict
from pathlib import Path
from ortools.sat.python import cp_model

here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
prior=here/"stutter_single_cut.json"
rows=json.loads(src.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
old=json.loads(prior.read_bytes())
def options(raw,extra):
    adj=defaultdict(list);obs=defaultdict(list)
    for name in ("E1","W1"):
        for t,c in enumerate(rows[name][1:],1):
            obs[c].append(((t-1+55*(name=="W1" and t>raw))%83,name=="W1" and t==raw))
    for k in range(26):
        u,v=(rows["W1"][t+k] for t in (34,64))
        adj[u].append((v,2));adj[v].append((u,-2))
    for c,phase,hit in extra:obs[c].append((phase,hit))
    done=set();parts=[]
    for start in obs:
        if start in done:continue
        rel={start:0};stack=[start]
        while stack:
            u=stack.pop()
            for v,step in adj[u]:
                x=(rel[u]+step)%83
                if v not in rel:rel[v]=x;stack.append(v)
                else:assert rel[v]==x
        done.update(rel)
        reads={( (r-z)%83,hit) for c,r in rel.items() for z,hit in obs[c]}
        used={v for v,_ in reads}
        dest={(v-1-55*h)%83 for v,h in reads}
        if used & dest:return
        shifts=set(range(83))
        for v,h in reads:
            if h:shifts.intersection_update({-v%83})
            else:shifts.discard(-v%83)
            shifts.discard((27-v)%83)
        shifts.difference_update((-v)%83 for v in dest)
        if not shifts:return
        parts.append((rel,used,dest,sorted(shifts)))
    # An anchored component consumes actual initial slots and head positions.
    occupied=set();read=set();forbid=set()
    for rel,used,dest,shifts in parts:
        if len(shifts)!=1:continue
        x=shifts[0]
        slots={(r+x)%83 for r in rel.values()}
        a={(v+x)%83 for v in used};b={(v+x)%83 for v in dest}
        if occupied&slots or read&b or forbid&a:return
        occupied|=slots;read|=a;forbid|=b
    return parts

def solve(raw,extra,stream=(),limit=30):
    parts=options(raw,extra);assert parts
    m=cp_model.CpModel();head=[m.new_bool_var("") for _ in range(83)]
    owners=[[] for _ in range(83)];choices=[]
    origins={c:m.new_int_var(0,82,f"x{c}") for c in set(stream)}
    for h in range(83):m.add_implication(head[h],head[(h-1-55*(h==0))%83].Not())
    for rel,used,dest,shifts in parts:
        picks=[]
        for x in shifts:
            use=m.new_bool_var("");picks.append(use)
            for c,v in rel.items():
                owners[(x+v)%83].append(use)
                if c in origins:m.add(origins[c]==(x+v)%83).only_enforce_if(use)
            for v in used:m.add_implication(use,head[(x+v)%83])
            for v in dest:m.add_implication(use,head[(x+v)%83].Not())
        m.add_exactly_one(picks);choices.append(picks)
    # Include third-panel labels absent from both earlier panels in root matching.
    for c in set(stream)-{c for rel,_,_,_ in parts for c in rel}:
        picks=[]
        for x in range(83):
            use=m.new_bool_var("");picks.append(use);owners[x].append(use)
            m.add(origins[c]==x).only_enforce_if(use)
        m.add_exactly_one(picks)
    for group in owners:m.add_at_most_one(group)
    phase=0
    for i,c in enumerate(stream):
        h=m.new_int_var(0,82,"read")
        wrap=m.new_bool_var("wrap")
        m.add(h+phase==origins[c]+83*wrap)
        m.add_element(h,head,1)
        hit=m.new_bool_var("trigger")
        m.add(h==0).only_enforce_if(hit);m.add(h!=0).only_enforce_if(hit.Not())
        new=m.new_int_var(0,82,"phase")
        wrap2=m.new_bool_var("carry")
        m.add(new+83*wrap2==phase+1+55*hit)
        phase=new
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=limit
    status=solver.solve(m)
    result=dict(status=solver.status_name(status),branches=solver.num_branches)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        root=[None]*83
        for (rel,_,_,shifts),picks in zip(parts,choices):
            x=next(v for v,f in zip(shifts,picks) if solver.value(f))
            for c,r in rel.items():root[(x+r)%83]=c
        for c in origins:root[solver.value(origins[c])]=c
        unused=iter(sorted(set(range(83))-set(root)))
        root=[c if c is not None else next(unused) for c in root]
        words=[];H=set()
        for seq in [rows["E1"][1:],rows["W1"][1:],list(stream) if stream else [c for c,_,_ in extra]]:
            deck=root.copy();word=[]
            for c in seq:
                h=deck.index(c);word.append(h);H.add(h)
                n=56 if h==0 else 1
                deck=deck[n:]+deck[:n]
            words.append(word)
        assert 0 not in words[0] and [i+1 for i,h in enumerate(words[1]) if h==0]==[raw]
        assert words[1][33:59]==words[1][63:89] and (stream or [v==0 for v in words[2]]==[h for _,_,h in extra])
        assert all((h-1-55*(h==0))%83 not in H for h in H)
        result.update(root=root,heads=sorted(H),third_hits=[i+1 for i,v in enumerate(words[2]) if v==0],key_hash=hashlib.sha256(repr((root,sorted(H))).encode()).hexdigest())
    return result

def main():
    out=[]
    target=rows["E2"][1:]
    for case in old["joint"]:
        raw=case["raw"];v=case["result"]
        rng=random.Random(raw);deck=v["root"].copy();ctrl=[];hits=[]
        for t in range(32):
            h=0 if t%9==4 else rng.choice(v["heads"])
            ctrl.append(deck[h]);hits.append(h==0)
            step=56 if h==0 else 1;deck=deck[step:]+deck[:step]
        z=0;given=[]
        for c,h in zip(ctrl,hits):
            given.append((c,z,h));z=(z+1+55*h)%83
        assert options(raw,given)
        ctrlresult=solve(raw,given)
        assert "root" in ctrlresult
        tests=[]
        for n in (len(target),40,32,28):
            result=solve(raw,[],target[:n],30)
            tests.append(dict(n=n,**result))
            print(raw,n,result["status"],result["branches"],flush=True)
            if "root" in result:break
        out.append(dict(raw=raw,tests=tests,control=ctrlresult["key_hash"]))
        Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=out,scope="Common body root, E1/W1 full N1691 constraints; raw E2 starts at 1, any number of trigger reads. Exposed E2 used retrospectively.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,Path(__file__))})))

if __name__=="__main__":main()
