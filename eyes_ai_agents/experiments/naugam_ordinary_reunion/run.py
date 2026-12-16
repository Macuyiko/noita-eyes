"""Common ordinary headers via two persistent label transpositions on a virtual deck."""
import hashlib
import importlib.util
import json
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/'experiments/naugam_resync_pairing'
spec=importlib.util.spec_from_file_location('pairing', OLD/'run.py')
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
def digest(obj):
    return hashlib.sha256(json.dumps(obj,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def save(name,obj):
    (HERE/name).write_text(json.dumps(obj,indent=2))

def decode(key,row):
    deck=key.copy()
    heads=[]
    states=[deck.copy()]
    for c in row:
        h=deck.index(c)
        if h>=41:
            return heads,states,h
        heads.append(h)
        j=(h+33)%83
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-8:]+deck[:-8]
        states.append(deck)
    return heads,states,None

def fit(name,rows,header):
    model,positions,_=old.model(rows,None)
    headvars=[]
    for b,H in enumerate(header):
        assert H not in rows[b]
        if H not in positions:
            positions[H]=model.new_int_var(0,82,f'virtual_{H}')
        # Virtual deck = root rotated right by eight, with both swaps omitted.
        x=positions[H]
        model.add(x>=8)
        model.add(x<=48)
        y=model.new_int_var(0,82,f'passive_{b}')
        model.add_modulo_equality(y,x+33,83)
        for c in set(rows[b]):
            model.add(y!=positions[c])
        headvars.append(x)
    model.add_all_different(list(positions.values()))
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=120
    solver.parameters.num_search_workers=16
    solver.parameters.log_search_progress=True
    with (HERE/(name+'.log')).open('w') as log:
        solver.parameters.log_to_stdout=False
        solver.log_callback=log.write
        status=solver.solve(model)
    rec=dict(status=solver.status_name(status),seconds=solver.wall_time,branches=solver.num_branches,rows=rows,headers=header)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        virtual=[None]*83
        for c,x in positions.items():
            virtual[solver.value(x)]=c
        absent=iter(sorted(set(range(83))-set(positions)))
        virtual=[next(absent) if x is None else x for x in virtual]
        key=virtual[8:]+virtual[:8]
        states=[]
        words=[]
        for H,row in zip(header,rows):
            h,ss,err=decode(key,[H]+row)
            assert err is None and len(h)==50
            states.append(ss)
            words.append(h)
        assert all(words[0][a:b]==words[1][a:b] for a,b in [(1,25),(29,33),(37,50)])
        distances={t:sum(a!=b for a,b in zip(states[0][t],states[1][t])) for t in (1,25,29,33,37,50)}
        assert min(distances.values())>0
        rec.update(key=key,key_sha256=digest(key),inputs=words,deck_differences=distances)
    save(name+'.json',rec)
    print(name,rec['status'],rec['seconds'],rec.get('deck_differences'),flush=True)
    return rec

def main():
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values()))==1036
    src=json.loads((OLD/'source0.json').read_text())
    rows=json.loads((OLD/'source0.input.json').read_text())['rows']
    virtual=src['key']
    options=[[virtual[x] for x in range(8,49) if virtual[x] not in r and virtual[(x+33)%83] not in r] for r in rows]
    header=next([a,b] for a in options[0] for b in options[1] if a!=b)
    root=virtual[8:]+virtual[:8]
    assert all(decode(root,[h]+r)[2] is None for h,r in zip(header,rows))
    control=fit('control',rows,header)
    if 'key' not in control:
        return
    target=[corpus[n] for n in ('E1','W1')]
    rec=fit('actual',[r[1:50] for r in target],[r[0] for r in target])
    if 'key' in rec:
        save('extension.json',[dict(first_illegal_raw=len(h),illegal_head=err,cell=r[len(h)] if err is not None else None) for r in target for h,_,err in [decode(rec['key'],r)]])
if __name__=='__main__':
    main()
