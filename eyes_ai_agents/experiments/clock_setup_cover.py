"""Build physical setup cycles and replay shared time-only read palettes."""
from pathlib import Path
from hashlib import sha256
from random import Random
import json
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix
from clock_successive_roots import source, source_rows, names, groups, facts

here=Path(__file__).parent
prior=here/"clock_successive_roots.json"
counts=json.loads(prior.read_bytes())["skipped_counts"][-1]["example"][0]
lengths=[1,2,3,4,8]


def maps(cycles):
    assert sorted(x for cycle in cycles for x in cycle)==list(range(83))
    return {n:{x:cycle[(j+k)%len(cycle)] for cycle in cycles for j,x in enumerate(cycle)}
            for n,k in zip(names,counts)}


def plant():
    rng=Random(1991)
    cards=list(range(83))
    rng.shuffle(cards)
    cycles=[]
    for size in [8]*4+[4]*6+[3]*4+[2]*6+[1]*3:
        cycles.append(cards[:size])
        cards=cards[size:]
    decks=maps(cycles)
    inverse={n:{y:x for x,y in d.items()} for n,d in decks.items()}
    last=set()
    rows={n:[0] for n in names}
    for t in range(1,max(map(len,source_rows.values()))):
        palette=rng.sample(sorted(set(range(83))-last),26)
        reads={n:rng.choice(palette) for n in names}
        for ns,end in groups:
            if t<=end:
                match=[h for h in palette if len({inverse[n][h] for n in ns})==1]
                for n in ns:
                    reads[n]=match[0]
        for n in names:
            if t<len(source_rows[n]):
                rows[n].append(inverse[n][reads[n]])
        last=set(palette)
    return rows


def replay(rows,cycles):
    decks=maps(cycles)
    required=[{decks[n][row[t]] for n,row in rows.items() if t<len(row)}
              for t in range(1,max(map(len,rows.values())))]
    assert all(not a&b for a,b in zip(required,required[1:]))
    for i,needed in enumerate(required):
        excluded=set.union(*required[max(0,i-1):i+2])
        needed.update(sorted(set(range(83))-excluded)[:26-len(needed)])
    palettes=list(map(sorted,required))
    assert all(len(p)==26 for p in palettes)
    assert all(set(a).isdisjoint(b) for a,b in zip(palettes,palettes[1:]))
    tapes={}
    for n,row in rows.items():
        inverse={y:x for x,y in decks[n].items()}
        tape=[p.index(decks[n][x]) for p,x in zip(palettes,row[1:])]
        assert [inverse[p[h]] for h,p in zip(tape,palettes)]==row[1:]
        tapes[n]=tape
    for ns,end in groups:
        assert len({tuple(tapes[n][:end]) for n in ns})==1
    return palettes


def search(rows,sizes):
    ties,_=facts(rows)
    rng=Random(1991001)
    pool={}
    # A bit at index t represents a read at tick t for this root slot.
    for size in sizes:
        slots={c:[0]*size for c in range(83)}
        for n,k in zip(names,counts):
            for t,c in enumerate(rows[n][1:],1):
                slots[c][k%size]|=1<<t
        choices=[c for c,ts in slots.items() if all(not (v & (v<<1)) for v in ts)
                 and all((counts[names.index(a)]-counts[names.index(b)])%size==0 for a,b in ties.get(c,{}))]
        allowed={}
        for d in range(1,size):
            for c in choices:
                allowed[c,d]={x for x in choices if x!=c and all(
                    not (v & ((w<<1)|(w>>1))) for j,v in enumerate(slots[c])
                    for w in [slots[x][(j-d)%size]])}
        for c in choices:
            for _ in range(60 if size>2 else 1):
                cycle=[c]
                for j in range(1,size):
                    options=set.intersection(*(allowed[x,j-i] for i,x in enumerate(cycle)))
                    if not options:break
                    if size==2:
                        for x in options:pool[frozenset([c,x])]=[c,x]
                    cycle.append(rng.choice(sorted(options)))
                if len(cycle)==size:pool[frozenset(cycle)]=cycle
    cycles=list(pool.values())
    mat=np.zeros((83,len(cycles)),dtype=np.int8)
    for i,cycle in enumerate(cycles):mat[cycle,i]=1
    opt=milp(c=np.array([0 if len(c)==1 else len(c) for c in cycles]),
             integrality=np.ones(len(cycles)),bounds=Bounds(0,1),
             constraints=LinearConstraint(csc_matrix(mat),1,1),
             options={"time_limit":30,"mip_rel_gap":1.0})
    out=dict(pool=len(pool),status=opt.message,sizes=list(sizes),uncovered=np.flatnonzero(mat.sum(axis=1)==0).tolist())
    if opt.x is not None:
        cover=[c for c,v in zip(cycles,opt.x) if v>.5]
        pals=replay(rows,cover)
        key=dict(cycles=cover,palettes=pals,counts=counts)
        out.update(key=key,key_hash=sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())
    return out


if __name__=="__main__":
    reports={}
    for kind,rows,sizes in [("plant",plant(),lengths),("eyes",source_rows,lengths),("plant_extended",plant(),range(1,9)),("eyes_extended",source_rows,range(1,9))]:
        r=search(rows,sizes)
        r["rows_hash"]=sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
        reports[kind]=r
        print(kind,r["pool"],r["status"],[len(c) for c in r.get("key",{}).get("cycles",[])],flush=True)
    paths=[source,prior,here/"clock_successive_roots.py",Path(__file__)]
    out=dict(results=reports,coordinates="All raw[1,end), retrospectively fitted. Shared time-only arbitrary ordered read palettes, a fixed setup permutation raised to the nine fixed powers. No holdout.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
