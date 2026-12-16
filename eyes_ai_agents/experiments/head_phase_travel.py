"""Head-to-head travel around a shared phase cycle with class-specific waiting."""
import hashlib
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model
from class_return_capacity import ROOT,build


def shape(rows):
    cycle=[0]
    while rows[0][cycle[-1]]!=cycle[0]:
        cycle.append(rows[0][cycle[-1]])
    assert len(cycle)==43
    idx={s:i for i,s in enumerate(cycle)}
    phase=[idx[s%20 if s<60 else s] for s in range(83)]
    for c,row in enumerate(rows):
        for x,y in enumerate(row):
            assert (phase[y]-phase[x])%43==int(x>=60 or x//20==c)
    return phase


def returns(word,ct):
    previous={}
    edges=[]
    for j,c in enumerate(ct):
        if c in previous:
            i=previous[c]
            edges.append((word[i],word[j],j-i,i,j))
        previous[c]=j
    return edges


def fit(rows,word,ct,mode):
    phase=shape(rows)
    m=cp_model.CpModel()
    letters=sorted(set(word))
    domain=range(20)
    x={c:m.new_int_var(0,19,'lane'+c) for c in letters}
    if mode in ['flexible','canonical']:
        slots=[m.new_int_var(0,59,'head'+c) for c in letters]
        m.add_all_different(slots)
        for c,s in zip(letters,slots):
            m.add_modulo_equality(x[c],s,20)
    # In flexible mode lanes follow cycle order; every head must have a
    # reserve successor. The three extra reserve slots can go in any gaps.
    if mode=='flexible':
        pos=[m.new_int_var(0,41,'phase') for _ in domain]
        m.add(pos[0]==0)
        for a,b in zip(pos,pos[1:]):
            m.add(b>=a+2)
        letters_at={c:m.new_int_var(0,41,'readphase'+c) for c in letters}
        for c in letters:
            m.add_element(x[c],pos,letters_at[c])
    seen=set()
    for a,b,g,i,j in sorted(returns(word,ct),key=lambda e:e[2]):
        if g>=43 or (a,b) in seen:
            continue
        seen.add((a,b))
        if a==b:
            return dict(status='INFEASIBLE',same_head=[i,j,a])
        if mode=='flexible':
            wrap=m.new_bool_var('wrap')
            dist=letters_at[b]-letters_at[a]+43*wrap
            m.add(dist>=2)
            m.add(dist<=g)
        else:
            pairs=[(u,v) for u in domain for v in domain if 2<=(phase[v]-phase[u])%43<=g]
            m.add_allowed_assignments([x[a],x[b]],pairs)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=45
    solver.parameters.num_search_workers=8
    status=solver.solve(m)
    out=dict(status=solver.status_name(status),branches=solver.num_branches)
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        out['phase']={c:solver.value(letters_at[c]) if mode=='flexible' else phase[solver.value(x[c])] for c in letters}
        assert all(0<(out['phase'][b]-out['phase'][a])%43<=g for a,b,g,*_ in returns(word,ct) if g<43)
    return out


def main():
    rows,cls=build(83,[20]*3)
    cp=ROOT/'data/corpus.json'
    receipt=ROOT/'experiments/hermetic_charts.json'
    cribs=json.loads(receipt.read_text())
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    rng=random.Random(1406)
    alphabet='abcdefghijklmnopqrstuv'
    heads=rng.sample(range(60),len(alphabet))
    word=''.join(rng.choices(alphabet,k=118))
    deck=list(range(83))
    ct=[]
    for c in word:
        h=heads[alphabet.index(c)]
        ct.append(deck[h])
        new=[0]*83
        for i,j in enumerate(rows[cls[h]]):
            new[j]=deck[i]
        deck=new
    reports={}
    for mode in ['canonical','flexible']:
        assert fit(rows,word,ct,mode)['status'] in ('OPTIMAL','FEASIBLE')
        for k,w in cribs['plaintext'].items():
            seq=data[k][cribs['raw_starts'][k]:]
            for shift in [0,7]:
                r=fit(rows,w,seq[shift:]+seq[:shift],mode)
                reports[f'{mode}/{k}/{shift}']=r
                print(mode,k,shift,r['status'],r.get('same_head',''),flush=True)
    me=Path(__file__).resolve()
    out=dict(results=reports,coords='site offsets within cited crib; add raw_starts to convert',raw_starts=cribs['raw_starts'],
        seed=1406,exposure='retrospective',key_sha256=hashlib.sha256(json.dumps([cls,rows]).encode()).hexdigest(),
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,receipt,me,me.with_name('class_return_capacity.py')]})
    me.with_suffix('.json').write_text(json.dumps(out))


if __name__=='__main__':
    main()
