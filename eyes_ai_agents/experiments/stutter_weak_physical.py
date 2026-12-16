"""Physical third-panel key test using the weak-repeat card components."""
import hashlib
import json
from pathlib import Path
from ortools.sat.python import cp_model
from stutter_weak_phase import parts,data,old,src,prior

def solve(raw,d,idx,stream,limit):
    m=cp_model.CpModel()
    H=[m.new_bool_var("") for _ in range(83)]
    for h in range(83):m.add_implication(H[h],H[(h-1-d*(h==0))%83].Not())
    # Recover all label origins from the same component offsets as the screen.
    # A singleton hit mask names the sole root slot holding this label.
    allcards=sorted(set(stream)|set(data["E1"][1:])|set(data["W1"][1:])); groups=parts(raw,d,idx,allcards)
    orig={c:m.new_int_var(0,82,"") for c in allcards}
    owners=[[] for _ in range(83)]
    for g in groups:
        picks=[]
        for local,slots,heads,dest,x in g:
            q=m.new_bool_var("");picks.append(q)
            for i in range(83):
                if slots>>i&1:owners[i].append(q)
                if heads>>i&1:m.add_implication(q,H[i])
                if dest>>i&1:m.add_implication(q,H[i].Not())
            for c,(_,possible) in zip(allcards,local):
                if possible.bit_count()==1:m.add(orig[c]==possible.bit_length()-1).only_enforce_if(q)
        m.add_exactly_one(picks)
    for group in owners:m.add_at_most_one(group)
    phase=0
    for c in stream:
        h=m.new_int_var(0,82,"")
        m.add(h+phase==orig[c]+83*m.new_bool_var(""))
        m.add_element(h,H,1)
        hit=m.new_bool_var("")
        m.add(h==0).only_enforce_if(hit);m.add(h!=0).only_enforce_if(hit.Not())
        new=m.new_int_var(0,82,"")
        m.add(new+83*m.new_bool_var("")==phase+1+d*hit)
        phase=new
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=limit
    status=solver.solve(m)
    result=dict(status=solver.status_name(status),branches=solver.num_branches,wall=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        root=[None]*83
        for c in allcards:root[solver.value(orig[c])]=c
        remaining=iter(sorted(set(range(83))-set(root)))
        root=[next(remaining) if c is None else c for c in root]
        words=[]
        for ct in (data["E1"][1:],data["W1"][1:],stream):
            deck=root.copy();word=[]
            for c in ct:
                h=deck.index(c);word.append(h);cut=1+d*(h==0)
                deck=deck[cut:]+deck[:cut]
            words.append(word)
        used=set(sum(words,[]))
        assert not any((h-1-d*(h==0))%83 in used for h in used)
        assert 0 not in words[0] and [i+1 for i,h in enumerate(words[1]) if h==0]==[raw]
        assert all(words[1][33+k]==words[1][63+k] for k in idx)
        result.update(root=root,heads=sorted(used),hits=[i+1 for i,h in enumerate(words[2]) if h==0],key_hash=hashlib.sha256(repr((root,sorted(used),d)).encode()).hexdigest())
    return result
if __name__=="__main__":
    import random
    idx=old["repeat_positions"]["indices"];records=[]
    case=old["joint"][0];v=case["result"];deck=v["root"].copy();rng=random.Random(1693);ctrl=[]
    for i in range(64):
        h=0 if i%7==3 else rng.choice(v["heads"])
        ctrl.append(deck[h]);n=56 if h==0 else 1;deck=deck[n:]+deck[:n]
    control=solve(case["raw"],55,idx,ctrl,45)
    assert "root" in control
    for _,p,t,d in old["repeat_positions"]["survivors"]:
        assert p==1
        r=solve(t+1,d,idx,data["E2"][1:],20)
        records.append(dict(raw=t+1,delta=d,**r))
        print(t+1,d,r["status"],round(r["wall"],2),flush=True)
        files=(Path(__file__),Path(__file__).with_name("stutter_weak_phase.py"),src,prior)
        Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=records,control=control,scope="Common body root, E1/W1 one trigger and 12 W1 equalities, full E2 with unrestricted special reads. Previously exposed.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
