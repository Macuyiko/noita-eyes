"""Necessary ordered original predecessors for the first read after a distinct prefix."""
import json
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from naugam_root_neighbors import control

def clauses(rows,n,d,s,k):
    constraints={}
    for name,row in rows.items():
        seen={}
        for t,c in enumerate(row):
            if c in seen:break
            for x in range(n):
                distances=[j for j in range(t+1) if (x+t*s-j*d)%n<k]
                r=min(distances,default=t+1)
                if r:
                    constraints.setdefault((c,x),[]).append((name,t,tuple(seen),r))
            seen[c]=t
    return constraints

def check(deck,cons,d):
    failures=[]
    for (c,x),rules in cons.items():
        if deck[x]!=c:continue
        for name,t,prefix,r in rules:
            before=[deck[(x-d*j)%len(deck)] for j in range(1,r+1)]
            ranks=[prefix.index(b) if b in prefix else -1 for b in before]
            if -1 in ranks or ranks!=sorted(ranks):
                failures.append((name,t,c,x,r,before))
    return failures

def oracle():
    cases=0
    for n in range(3,9):
        # Rotating-frame simulation, unit stride; identity deck WLOG via card renaming.
        for w in permutations(range(n)):
            deck=list(range(n));seen=[]
            for c in w:
                h=deck.index(c)
                moved=(c-h)%n
                before=[(c-i)%n for i in range(1,moved+1)]
                times=[seen.index(x) for x in before]
                assert times==sorted(times)
                j=(h+1)%n;deck[h],deck[j]=deck[j],deck[h]
                seen.append(c)
            cases+=1
    return cases

if __name__=="__main__":
    folder=Path(__file__).parent
    files=[folder.parent/"data/corpus.json",folder/"naugam_joint_pair_witness.json",folder/"naugam_guard_extension_refit.json",Path(__file__),folder/"naugam_root_neighbors.py"]
    rows={n:r[1:] for n,r in json.loads(files[0].read_bytes())["full"].items()}
    n=83;d=33;s=8;k=41
    key=json.loads(files[1].read_bytes())["physical_deck"]
    cons=clauses(rows,n,d,s,k)
    fails=check(key,cons,d)
    partial=json.loads(files[2].read_bytes())["result"]["12"]["physical_deck"]
    opening={name:rows[name][:end] for name,end in [('E1',61),('W1',61),('E4',54),('E5',54)]}
    assert not check(partial,clauses(opening,n,d,s,k),d)
    plant,planted_key=control(list(rows.values()),d,s,k)
    assert not check(planted_key,clauses(dict(zip(rows,plant)),n,d,s,k),d)
    # Derive legal initial identities for the first predecessor using all panels and distinct-body prefix.
    # Per-card one-dimensional domain obtained by allowing every motion count up to t.
    self_ok={c:{x for x in range(n) if all(r<=t for _,t,_,r in cons.get((c,x),[]))} for c in range(n)}
    allowed=set(range(n));slot=(18-d)%n
    for name,t,prefix,r in cons[60,18]:
        allowed.intersection_update(prefix)
    allowed={c for c in allowed if slot in self_ok[c] and c!=60}
    sizes={name:next((i for i,c in enumerate(w) if c in w[:i]),len(w)) for name,w in rows.items()}
    result=dict(oracle_permutations=oracle(),distinct_prefix_sizes=sizes,violations=fails,
                target_60_at_18=dict(predecessor_slot=slot,allowed=sorted(allowed),actual=key[slot],rules=cons[60,18]),
                coordinates="Common reset at raw1; t is body time (raw=t+1). All nine previously inspected panels. Constraint applies only while prefix through current read has distinct labels.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
    print(sizes,len(fails),sorted(allowed),key[slot],fails[:4])
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
