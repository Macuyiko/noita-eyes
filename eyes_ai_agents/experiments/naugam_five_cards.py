"""Direct position arithmetic for five distinguished cards; all other reads free."""
import hashlib
import json
from pathlib import Path
import random
from ortools.sat.python import cp_model

ROOT=Path(__file__).resolve().parents[1]


def test(text,cards):
    m=cp_model.CpModel()
    heads=[m.new_int_var(0,36,f'h{i}') for i in range(len(text))]
    pos={c:m.new_int_var(0,82,f'o{c}') for c in cards}
    m.add_all_different(list(pos.values()))
    for i,(c,h) in enumerate(zip(text,heads)):
        for tracked,p in list(pos.items()):
            nxt=m.new_int_var(0,82,f'p{tracked}_{i+1}')
            if tracked==c:
                m.add(p==h)
                m.add(nxt==p+42)
            else:
                m.add(p!=h)
                passive=m.new_bool_var('passive')
                m.add(p==h+40).only_enforce_if(passive)
                m.add(p!=h+40).only_enforce_if(~passive)
                wrap=m.new_bool_var('wrap')
                m.add(nxt==p+2-40*passive-83*wrap)
            pos[tracked]=nxt
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=40
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    log=[];solver.log_callback=log.append
    result=solver.solve(m)
    return dict(status=solver.status_name(result),branches=solver.num_branches,
                conflicts=solver.num_conflicts,search_started=any('Starting search at' in s for s in log),
                presolve_end=next((s.strip() for s in log if 'Starting search at' in s),None))


def run():
    src=ROOT/'data/corpus.json';data=json.loads(src.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    text=data['E3'][12:57];cards=[13,60,67,71,75]
    rng=random.Random(1425);deck=rng.sample(range(83),83);plant=[]
    for h in rng.choices(range(37),k=45):
        plant.append(deck[h]);deck[h],deck[h+40]=deck[h+40],deck[h];deck=deck[-2:]+deck[:-2]
    known=test(plant,sorted(set(plant),key=lambda c:(-plant.count(c),c))[:5])
    assert known['status'] in ('OPTIMAL','FEASIBLE')
    cases=[test(s,cards) for s in (text,text[1:],text[:-1])]
    return dict(controls=known,cases=cases,cards=cards,coords='E3 raw[12:57), [13:57), [12:56); retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})


if __name__=='__main__':
    r=run();print(r['cases'])
    Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2))
