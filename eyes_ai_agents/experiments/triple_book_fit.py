"""Check the attaining text windows against shared reversible state transitions."""
import hashlib,json
from pathlib import Path
from itertools import combinations
from ortools.sat.python import cp_model
from triple_book_screen import here,src,tracks
def fit(word,outputs,k,tag):
    m=cp_model.CpModel()
    states=[[m.new_int_var(0,k-1,'') for _ in range(len(word)+1)] for _ in outputs]
    # If the first three outputs differ, distinguish and canonically name those starts.
    if len({t[0] for t in outputs})==3:
        for j,s in enumerate(states):m.add(s[0]==j)
    occ=[(a,c,states[j][i],states[j][i+1]) for j,t in enumerate(outputs) for i,(a,c) in enumerate(zip(word,t,strict=True))]
    for (a,c,s,t),(b,d,u,v) in combinations(occ,2):
        if a!=b:
            if c==d:m.add(s!=u)
        elif c!=d:
            m.add(s!=u)
            m.add(t!=v)
        else:
            same=m.new_bool_var('')
            for x,y in [(s,u),(t,v)]:
                m.add(x==y).only_enforce_if(same)
                m.add(x!=y).only_enforce_if(same.Not())
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=8
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with (here/f'triple_book_fit_{tag}.log').open('w') as f:
        solver.log_callback=f.write
        status=solver.solve(m)
        f.write(solver.response_stats())
    res=dict(status=solver.status_name(status),branches=solver.num_branches,seconds=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        table={};reverse={};dec={}
        paths=[[solver.value(v) for v in seq] for seq in states]
        for tr,path in zip(outputs,paths):
            for a,c,s,t in zip(word,tr,path,path[1:]):
                assert table.setdefault((a,s),(c,t))==(c,t)
                assert reverse.setdefault((a,t),s)==s
                assert dec.setdefault((c,s),a)==a
        res['paths']=paths
    return res
if __name__=='__main__':
    inp=here/'triple_book_screen.json'
    records=json.loads(inp.read_bytes())
    w='abccabdcaabddcababbaabcdadcdab'
    outputs=[]
    for s in (0,1,2):
        track=[]
        for ch in w:
            a=ord(ch)-97
            track.append(4*s+a)
            s=(s+a+1)%6
        outputs.append(track)
    assert 'paths' in fit(w,outputs,6,'plant')
    reports={}
    for space in (False,True):
        for group in ('book','reversed','prose'):
            label=str((space,group))
            record=records[label]
            reports[label]=[fit(ex['word'],tracks,record['best'],f'{group}_{int(space)}_{j}') for j,ex in enumerate(record['examples'])]
            print(label,[r['status'] for r in reports[label]],flush=True)
    (here/'triple_book_fit.json').write_text(json.dumps(dict(results=reports,coords='same exposed raw0 triple as screen; closest windows only; partial reversible transitions',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,inp,Path(__file__))})))
