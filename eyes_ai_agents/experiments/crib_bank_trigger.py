"""Single-character trigger feasibility in the two-bank membership projection."""
from collections import Counter
import ast
import hashlib
import json
from pathlib import Path
import random

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent


def solve(pt,ct,trigger):
    segments=[[]]
    for i,(ch,c) in enumerate(zip(pt,ct)):
        segments[-1].append((ch,c))
        if i<len(ct)-1 and ch==trigger:segments.append([])
    m=cp_model.CpModel()
    groups={ch:m.NewBoolVar('') for ch in sorted(set(pt))}
    used=sorted(set(ct))
    # Unseen cards have identical constraints. Track their number in bank A.
    banks=[];unseen=[]
    for cells in segments:
        b={c:m.NewBoolVar('') for c in used}
        u=m.NewIntVar(0,83-len(used),'')
        m.Add(sum(b.values())+u==41)
        for ch,c in cells:m.Add(b[c]==groups[ch])
        banks.append(b);unseen.append(u)
    for t,(a,b) in enumerate(zip(banks,banks[1:])):
        losses=[]
        for c in used:
            lost=m.NewBoolVar('')
            m.Add(lost>=a[c]-b[c]);losses.append(lost)
        extra=m.NewIntVar(0,1,'')
        m.Add(extra>=unseen[t]-unseen[t+1]);m.Add(sum(losses)+extra<=1)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=15
    status=solver.Solve(m)
    result=dict(status=solver.StatusName(status),branches=solver.NumBranches())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        free=sorted(set(range(83))-set(used))
        states=[{c for c in used if solver.Value(b[c])}|set(free[:solver.Value(u)]) for b,u in zip(banks,unseen)]
        group={ch:solver.Value(var) for ch,var in groups.items()}
        assert all(len(s)==41 and all((c in s)==bool(group[ch]) for ch,c in cells) for cells,s in zip(segments,states))
        assert all(len(a-b)<=1 for a,b in zip(states,states[1:]))
        result.update(letters=[ch for ch,v in group.items() if v],initial=sorted(states[0]),exchanges=[[sorted(a-b),sorted(b-a)] for a,b in zip(states,states[1:])])
    return result


def main():
    qsrc=HERE/'naugam_transcribing_scan.py';source=HERE.parent/'data/corpus.json';prior=HERE/'crib_bank_exchanges.json'
    q=next(ast.literal_eval(n.value) for n in ast.parse(qsrc.read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='QUOTE')
    data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    row=data['E3'];pt=q.replace('\n',' ')[41:41+len(row)]
    rng=random.Random(1624);abc=sorted(set(pt));root=rng.sample(range(83),83);deck=root.copy()
    heads=dict(zip(abc,rng.sample(range(83),len(abc))))
    moves={a:rng.sample(range(41),41)+rng.sample(range(41,83),42) for a in abc}
    moves[' '][0],moves[' '][41]=moves[' '][41],moves[' '][0]
    plant=[]
    for a in pt:plant.append(deck[heads[a]]);deck=[deck[x] for x in moves[a]]
    control=solve(pt,plant,' ');assert 'initial' in control
    out=[]
    for r in json.loads(prior.read_bytes())['records']:
        shift=r['shift'];ct=row[shift:]+row[:shift];low=r['lower']
        res={c:solve(pt,ct,c) for c in abc if pt[:-1].count(c)>=low}
        print(shift,{c:x['status'] for c,x in res.items()},flush=True)
        out.append(dict(shift=shift,frequency_lower_bound=low,results=res))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,frequencies=Counter(pt[:-1]),plant=control,plant_key_hash=hashlib.sha256(json.dumps([root,heads,moves]).encode()).hexdigest(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,qsrc,prior,Path(__file__))})))

if __name__=='__main__':main()
