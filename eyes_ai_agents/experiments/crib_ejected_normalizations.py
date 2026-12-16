"""Sensitivity of the ejected-space and fixed-head tests to literal crib normalization."""
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from ortools.sat.python import cp_model
from allomorph_transcribing import QUOTE,encode,passes
from crib_ejected_space import forced

HERE=Path(__file__).resolve().parent


def balanced(txt,ct,cert):
    # Split a card's timeline at every ejection of that very card.
    # Within each resulting interval bank-A membership can only grow.
    seg=0;cells=[[]];eject=[]
    for a,c in zip(txt,ct):
        cells[seg].append((a,c))
        if a==' ':
            seg+=1;cells.append([]);eject.append(c)
    model=cp_model.CpModel()
    grp={a:model.NewBoolVar('') for a in sorted(set(txt))}
    for a in cert['chars']:model.Add(grp[a]==1)
    K=model.NewIntVar(41,42,'')
    used=sorted(set(ct));free=sorted(set(range(83))-set(used))
    states=[];us=[]
    for chunk in cells:
        state={c:model.NewBoolVar('') for c in used}
        unseen=model.NewIntVar(0,len(free),'')
        model.Add(sum(state.values())+unseen==K)
        for a,c in chunk:model.Add(state[c]==grp[a])
        states.append(state);us.append(unseen)
    for t,c in enumerate(eject):
        model.Add(states[t+1][c]==0)
        model.Add(us[t+1]>=us[t])
        for x in used:
            if x!=c:model.Add(states[t+1][x]>=states[t][x])
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8;solver.parameters.max_time_in_seconds=4
    status=solver.Solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return dict(status=solver.StatusName(status))
    states=[{c for c in used if solver.Value(st[c])}|set(free[:solver.Value(u)]) for st,u in zip(states,us)]
    letters={a for a in grp if solver.Value(grp[a])}
    assert all(len(s)==solver.Value(K) and all((c in s)==(a in letters) for a,c in chunk) for s,chunk in zip(states,cells))
    assert all(prev-nxt=={c} and len(nxt-prev)==1 for prev,nxt,c in zip(states,states[1:],eject))
    return dict(status='fit',letters=sorted(letters),initial=sorted(states[0]),incoming=[next(iter(b-a)) for a,b in zip(states,states[1:])])


def main():
    source=HERE.parent/'data/corpus.json'
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    row=full['E3'];base=QUOTE.replace('\n',' ')
    assert base.count('us the reveal')==1 and base.count('  ')==1
    variants={'supplied':base,'one_space':base.replace('  ',' '),'to_reveal':base.replace('us the reveal','us to reveal'),'both':base.replace('  ',' ').replace('us the reveal','us to reveal')}
    records=[];cache={}
    for profile,source_text in variants.items():
        for name,stream in [('target',row),('rotate',row[len(row)//2:]+row[:len(row)//2])]:
            result=[]
            for start in range(len(source_text)-len(stream)+1):
                txt=source_text[start:start+len(stream)];key=(txt,name)
                if key not in cache:
                    roles=forced(txt,stream)
                    pt,_=encode(txt,'free');repeat=bool(passes(pt,np.array(stream),pt,83))
                    fit=balanced(txt,stream,roles) if len(roles['required'])<=42 else dict(status='bound')
                    cache[key]=dict(lower=len(roles['required']),repeat=repeat,bank=fit,doubled='  ' in txt)
                result.append(dict(start=start,**cache[key]))
            print(profile,name,len(result),sum(r['bank']['status']=='fit' for r in result),sum(r['repeat'] and r['bank']['status']=='fit' for r in result),result[41]['bank']['status'],result[41]['lower'],result[41]['repeat'],flush=True)
            records.append(dict(profile=profile,kind=name,results=result))
    rng=random.Random(1626)
    controls=[]
    for name,txt in variants.items():
        text=txt[41:41+len(row)]
        heads=dict(zip(sorted(set(text)),rng.sample(range(83),len(set(text)))))
        k=41 if heads[' ']<41 else 42
        root=rng.sample(range(83),83);deck=root.copy()
        rows={a:rng.sample(range(41),41)+rng.sample(range(41,83),42) for a in heads}
        p=list(range(83));x=heads[' '];y=rng.choice(list(range(41,83) if x<41 else range(41)))
        p[x],p[y]=p[y],p[x];rows[' ']=p
        ct=[]
        for a in text:ct.append(deck[heads[a]]);deck=[deck[x] for x in rows[a]]
        roles=forced(text,ct);pt,_=encode(text,'free')
        assert len(roles['required'])<=k and passes(pt,np.array(ct),pt,83) and balanced(text,ct,roles)['status']=='fit'
        controls.append(hashlib.sha256(json.dumps([root,heads,rows]).encode()).hexdigest())
    files=[source,Path(__file__),HERE/'naugam_transcribing_scan.py',HERE/'allomorph_transcribing.py',HERE/'crib_ejected_space.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,controls=controls,raw='entire E3 raw0:137; source offsets counted after normalization',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
