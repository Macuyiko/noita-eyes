"""Common clock on 83 phases; only doubled designated plaintext letters can double."""
import hashlib
import json
from pathlib import Path
import random

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
def run(rows, name):
    n=83;k=37
    seen=[set() for _ in range(n)]
    for row in rows:
        for i,c in enumerate(row):seen[i%n].add(c)
    shared=[a & (seen[i-1]|seen[(i+1)%n]) for i,a in enumerate(seen)]
    bound=max(map(len,shared))
    cut=next((i for i,v in enumerate(shared) if not v),None)
    if cut is None:return dict(lower=bound,status='cyclic coloring untested')
    # Color each sustained run of one shared eye with one plaintext letter.
    colors=[{} for _ in range(n)]
    for step in range(1,n):
        i=(cut+step)%n
        for c in sorted(shared[i]):
            if c in colors[i-1]:colors[i][c]=colors[i-1][c]
        free=iter(sorted(set(range(bound))-set(colors[i].values())))
        for c in sorted(shared[i]-colors[i].keys()):colors[i][c]=next(free)
    model=cp_model.CpModel()
    use=[[model.new_bool_var(f'u{i}_{c}') for c in range(n)] for i in range(n)]
    for i, forced in enumerate(seen):
        model.add(sum(use[i])==k)
        for c in forced:model.add(use[i][c]==1)
        for c in set(range(n))-(forced & seen[i-1]):
            model.add_bool_or([~use[i][c],~use[i-1][c]])
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=45
    solver.parameters.num_search_workers=16
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    log=HERE/f'clock_soft_doubles_{name}.log'
    with log.open('w') as stream:
        solver.log_callback=lambda text:stream.write(text+'\n')
        status=solver.solve(model)
    result=dict(lower=bound,peak=[i for i,v in enumerate(shared) if len(v)==bound],status=solver.status_name(status),
                branches=solver.num_branches,conflicts=solver.num_conflicts,seconds=solver.wall_time)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return result
    tables=[]
    for i in range(n):
        table=[None]*k
        for c,h in colors[i].items():table[h]=c
        remaining=iter(c for c in range(n) if solver.value(use[i][c]) and c not in colors[i])
        tables.append([next(remaining) if c is None else c for c in table])
    possible=set()
    for i,table in enumerate(tables):
        assert len(set(table))==k
        prev=tables[i-1]
        possible.update((prev.index(c),table.index(c)) for c in set(table)&set(prev))
    assert possible=={(h,h) for h in range(bound)}
    for row in rows:
        heads=[tables[t%n].index(c) for t,c in enumerate(row)]
        assert [tables[t%n][h] for t,h in enumerate(heads)]==row
    result.update(tables=tables,keyHash=hashlib.sha256(bytes(x for table in tables for x in table)).hexdigest())
    return result

def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())
    rows=[data['full'][s][1:] for s in data['names']]
    rng=random.Random(1886);control=[]
    for row in rows:
        m=rng.sample(range(83),83);control.append([m[c] for c in row])
    # Plant five disjoint consecutive runs at a common phase; all other
    # phase palettes start from a circular independent 37-slot pattern.
    plant_tables=[[(t+2*h)%83 for h in range(37)] for t in range(83)]
    plant_tables[1][:5]=plant_tables[0][:5]
    plants=[[plant_tables[t][h] for t in range(83)] for h in range(37)]
    gate=run(plants,'plant')
    assert gate.get('tables') and gate['lower']==5
    # Shift the entire second lap together. This keeps both laps' internal
    # order, cross-panel synchrony, overlaps, and frequencies intact.
    shifts=[]
    for delta in range(83):
        seen=[set() for _ in range(83)]
        for row in rows:
            for t,c in enumerate(row):seen[(t+(delta if t>=83 else 0))%83].add(c)
        shifts.append(max(len(x&(seen[i-1]|seen[(i+1)%83])) for i,x in enumerate(seen)))
    return dict(lapShiftLower=shifts,plant={k:v for k,v in gate.items() if k!='tables'},target=run(rows,'target'),control=run(control,'control'),
        plantHash=hashlib.sha256(bytes(x for table in plant_tables for x in table)).hexdigest(),controlSeed=1886,
        frame='common raw1 reset, phase (raw-1) mod83; 1027 body cells, all previously inspected; retroactive fit with no plaintext ties',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
