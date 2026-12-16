"""Common-root Naugam stutter edit distances with a projected circular deck."""
from pathlib import Path
from hashlib import sha256
import gzip,json
from random import Random
from ortools.sat.python import cp_model

source=Path(__file__).parent.parent/"data/corpus.json"
rows=json.loads(source.read_bytes())["full"]


def read(root,word):
    deck=root[:];inputs=[]
    for c in word:
        h=deck.index(c);inputs.append(h)
        j=(h+1)%len(deck)
        deck[h],deck[j]=deck[j],deck[h]
    return inputs


def circular_model(words,size):
    model=cp_model.CpModel()
    cards=sorted(set(words[0]+words[1]))
    initial={c:model.new_int_var(0,size-1,"") for c in cards}
    model.add_all_different(initial.values())
    model.add(initial[cards[0]]==0)
    traces=[]
    for word in words:
        positions=initial.copy()
        tape=[]
        remaining=set(word)
        for t,c in enumerate(word):
            h=positions[c];tape.append(h)
            after=model.new_int_var(0,size-1,"")
            model.add_modulo_equality(after,h+1,size)
            remaining=set(word[t+1:])
            updated={}
            for x in remaining:
                if x==c:
                    updated[x]=after
                else:
                    before=positions[x]
                    bumped=model.new_bool_var("")
                    model.add(before==after).only_enforce_if(bumped)
                    model.add(before!=after).only_enforce_if(~bumped)
                    out=model.new_int_var(0,size-1,"")
                    model.add(out==h).only_enforce_if(bumped)
                    model.add(out==before).only_enforce_if(~bumped)
                    updated[x]=out
            positions=updated
        traces.append(tape)
    flags=[]
    for a,b in zip(*traces):
        flag=model.new_bool_var("")
        model.add(a!=b).only_enforce_if(flag)
        model.add(a==b).only_enforce_if(~flag)
        flags.append(flag)
    model.minimize(sum(flags))
    return model,initial,flags


def run(label,words,size,seconds):
    model,initial,flags=circular_model(words,size)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.num_search_workers=16
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with gzip.open(Path(__file__).with_suffix("."+label+".log.gz"),"wt",encoding="utf-8") as log:
        solver.log_callback=log.write
        status=solver.solve(model)
    result=dict(status=solver.status_name(status),lower=solver.best_objective_bound,seconds=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        deck=[None]*size
        for c,h in initial.items():deck[solver.value(h)]=c
        missing=iter(sorted(set(range(size))-set(initial)))
        deck=[next(missing) if c is None else c for c in deck]
        tapes=[read(deck,w) for w in words]
        edits=[i for i,(a,b) in enumerate(zip(*tapes)) if a!=b]
        assert edits==[i for i,f in enumerate(flags) if solver.value(f)]
        result.update(deck=deck,edits=edits,score=len(edits))
    print(label,{k:v for k,v in result.items() if k not in ("deck","edits")},flush=True)
    return result


if __name__=="__main__":
    from itertools import permutations
    rng=Random(1999)
    w=[[rng.randrange(7) for _ in range(10)] for j in range(2)]
    known=min(sum(x!=y for x,y in zip(read(list(d),w[0]),read(list(d),w[1]))) for d in permutations(range(7)) if d[0]==0)
    control=run("tiny",w,7,10)
    assert control["score"]==control["lower"]==known
    results={}
    for n,m,end in [("E1","W1",50),("E4","E5",43)]:
        start=next(i for i in range(1,end) if rows[n][i]!=rows[m][i])
        words=[rows[q][start:end] for q in (n,m)]
        r=run(n+m,words,83,60)
        if "deck" in r:
            # Invert the common ciphertext prefix to recover a common body reset deck.
            base=r["deck"][:]
            for c in reversed(rows[n][1:start]):
                h=base.index(c);j=(h-1)%83
                base[h],base[j]=base[j],base[h]
            tapes=[read(base,rows[q][1:end]) for q in (n,m)]
            assert [i+1 for i,(a,b) in enumerate(zip(*tapes)) if a!=b]==[start+i for i in r["edits"]]
            r["root"]=base
        r["start_raw"]=start;r["end_raw"]=end
        results[n+"/"+m]=r
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=results,control=control,coordinates="Exact physical inverse from common body reset raw1, comparing through raw end exclusive. Arbitrary initial circle, normalized nonzero D=1, S=0; simultaneous head agreements invariant under any common S and nonzero D. No read alphabet cap, no universal guard, no held-out claim.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
