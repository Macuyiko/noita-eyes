import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model

from run import CORPUS, HERE, NAMES, action, plant, sha, trace


def reverse_move(deck,h,z):
    t=h+1
    out=list(deck)
    out[h],out[t],out[z]=deck[t],deck[z],deck[h]
    return out


def boundary(root,word,chart):
    deck=list(root)
    for c in word:
        h=deck.index(c)
        assert h%2==1
        deck=action(deck,h,chart[(h-1)//2])
    return deck


def solve_centre(rows,chart,cut,seconds,workers,log=None,hint=None,h1=False,support=None):
    prefix=rows[0][:cut]
    assert all(row[:cut]==prefix for row in rows)
    limbs=[prefix[::-1],*[r[cut:] for r in rows]]
    n=1+2*len(chart)
    m=cp_model.CpModel()

    def fresh(tag,cards):
        return {c:m.new_int_var(0,n-1,f'p{tag}_{c}') for c in sorted(set(cards))}

    root=fresh('centre',[c for limb in limbs for c in limb])
    m.add_all_different(root.values())
    supported_pairs=0
    if support is not None:
        for label,position in root.items():
            slots=support['single'][str(label)]
            m.add_linear_expression_in_domain(position,cp_model.Domain.from_values(slots))
        for entry in support['pairs']:
            a,b=entry['labels']
            if a in root and b in root:
                m.add_allowed_assignments([root[a],root[b]],entry['positions'])
                supported_pairs+=1
    pivot_hint=boundary(hint,prefix,chart) if hint else None
    hint_count=0
    if pivot_hint:
        for c,p in root.items():
            m.add_hint(p,pivot_hint.index(c))
            hint_count+=1
    steps=[]
    for arm,limb in enumerate(limbs):
        backward=arm==0
        source=root
        suggested=pivot_hint
        operations=[]
        for t,c in enumerate(limb):
            u=m.new_int_var(0,len(chart)-1,f'u{arm}_{t}')
            operations.append(u)
            h=2*u+1
            if not backward:
                m.add(source[c]==h)
            else:
                m.add(source[c]==h+1)
            if suggested:
                slot=suggested.index(c)
                if not backward and slot%2:
                    actor=(slot-1)//2
                    m.add_hint(u,actor)
                    hint_count+=1
                    suggested=action(suggested,slot,chart[actor])
                elif backward and slot and not slot%2:
                    actor=(slot-2)//2
                    m.add_hint(u,actor)
                    hint_count+=1
                    suggested=reverse_move(suggested,slot-1,chart[actor])
                else:
                    suggested=None
            if t+1==len(limb):
                continue
            z=m.new_int_var(0,n-1,f'z{arm}_{t}')
            m.add_element(u,list(chart),z)
            target=fresh(f'{arm}_{t}',limb[t+1:])
            for k,after in target.items():
                if suggested:
                    m.add_hint(after,suggested.index(k))
                    hint_count+=1
                if k==c:
                    m.add(after==h+(0 if backward else 1))
                    continue
                old=source[k]
                first,second=h+(0 if backward else 1),z
                nxt_first,nxt_second=z,h+(1 if backward else 0)
                a=m.new_bool_var(f'x{arm}_{t}_{k}')
                b=m.new_bool_var(f'y{arm}_{t}_{k}')
                m.add(old==first).only_enforce_if(a)
                m.add(old!=first).only_enforce_if(~a)
                m.add(old==second).only_enforce_if(b)
                m.add(old!=second).only_enforce_if(~b)
                m.add(after==nxt_first).only_enforce_if(a)
                m.add(after==nxt_second).only_enforce_if(b)
                m.add(after==old).only_enforce_if([~a,~b])
            source=target
        steps.append(operations)
    branch=[steps[i][0] for i in range(1,len(steps)) if steps[i]]
    open_labels=[row[cut] for row in rows if len(row)>cut]
    if len(branch)>1 and len(set(open_labels))==len(open_labels):
        m.add_all_different(branch)
    full_ops=[steps[0][::-1]+t for t in steps[1:]]
    equal={}
    def same(a,b):
        k=tuple(sorted((a.index,b.index)))
        if k not in equal:
            x=m.new_bool_var(f'e{k[0]}_{k[1]}')
            equal[k]=x
            m.add(a==b).only_enforce_if(x)
            m.add(a!=b).only_enforce_if(~x)
        return equal[k]
    seen=set()
    for row,ops in zip(rows,full_ops):
        earlier={}
        for b,c in enumerate(row):
            if c in earlier and b-earlier[c]<=8:
                a=earlier[c]
                key=tuple(t.index for t in ops[a:b+1])
                if key not in seen:
                    seen.add(key)
                    m.add_bool_or([same(ops[j],ops[i]) for j in (a,b) for i in range(a+1,b)])
            earlier[c]=b
    if h1:
        assert len(rows[2])>=105
        for i in range(40,70):
            m.add(full_ops[2][i]==full_ops[2][i+35])

    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.num_search_workers=workers
    solver.parameters.random_seed=1201
    if log:
        output=[]
        solver.parameters.log_search_progress=True
        solver.parameters.log_to_stdout=False
        solver.log_callback=output.append
    verdict=solver.solve(m)
    result=dict(status=solver.status_name(verdict),seconds=solver.wall_time,branches=solver.num_branches,
                conflicts=solver.num_conflicts,cut=cut,hints=hint_count,return_clauses=len(seen),h1=h1)
    if support is not None:
        result.update(supported_labels=len(root),supported_pairs=supported_pairs)
    if log:
        log.write_text('\n'.join(output),encoding='utf-8')
        result['log_sha256']=sha(log.read_bytes())
    if verdict in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        out=[None]*n
        for c,p in root.items():
            out[solver.value(p)]=c
        extras=iter(sorted(set(range(n))-root.keys()))
        pivot=[next(extras) if c is None else c for c in out]
        start=pivot.copy()
        backward=[]
        for c in prefix[::-1]:
            slot=start.index(c)
            assert slot and not slot%2
            actor=(slot-2)//2
            backward.append(actor)
            start=reverse_move(start,slot-1,chart[actor])
        assert boundary(start,prefix,chart)==pivot
        heads=trace(rows,chart,start)
        assert all(w==[solver.value(x) for x in ops] for w,ops in zip(heads,full_ops))
        result.update(deck=start,pivot_deck=pivot,heads=heads)
    return result


def tiny():
    chart=[0,1]
    roots=list(itertools.permutations(range(5)))
    rng=random.Random(144401)
    yes=0
    for trial in range(28):
        w0=[0,1]+rng.choices(range(5),k=4)
        w1=[0,1]+rng.choices(range(5),k=4)
        rows,known=plant([w0,w1],chart,trial)
        if trial%2:
            rows[1][3]=rng.randrange(5)
        expected=any(all(len(w)==6 for w in trace(rows,chart,root)) for root in roots)
        actual=solve_centre(rows,chart,2,2,1)
        assert actual['status']==('OPTIMAL' if expected else 'INFEASIBLE')
        yes+=expected
    assert 0<yes<28
    return dict(cases=28,roots=len(roots),accepted=yes)


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    previous=(HERE/'result.json').read_bytes()
    receipt=json.loads(previous)
    assert receipt['corpus_sha256']==sha(raw) and receipt['code_sha256']==sha((HERE/'run.py').read_bytes())
    chart=receipt['chart']
    rows=[full[name][1:] for name in NAMES]
    related,known=plant(rows,chart,1201001)
    assert known==receipt['plant']
    hints={c['kind']:c['deck'] for c in receipt['cases'] if c['depth']==40}
    assert set(hints)=={'plant','eyes'}
    out=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),prior_sha256=sha(previous),
             tiny=tiny(),cases=[])

    def launch(tag,dataset,depth,budget,h1=False):
        sample=[r[:depth] for r in dataset]
        name=f'centre_{tag}_{depth or "full"}'+('_h1' if h1 else '')
        result=solve_centre(sample,chart,24,budget,16,HERE/(name+'.log'),hints.get(tag),h1)
        result.update(kind=tag,label=name,depth=depth,prefix_sha256=sha(json.dumps(sample).encode()))
        if 'deck' in result:
            lengths=[len(x) for x in trace(dataset,chart,result['deck'])]
            result['first_unreadable_raw']=[a+1 if a<len(b) else None for a,b in zip(lengths,dataset)]
            hints[tag]=result['deck']
        out['cases'].append(result)
        (HERE/'centre.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
        print(name,result['status'],result['seconds'],result.get('first_unreadable_raw'),flush=True)
        return 'deck' in result

    for depth,budget in ((48,20),(56,25),(64,35),(80,45),(None,60)):
        if not launch('plant',related,depth,budget) or not launch('eyes',rows,depth,budget):
            return
    h1,known=plant(rows,chart,1201002,True)
    if launch('plant_h1',h1,None,60,True):
        launch('eyes',rows,None,60,True)


if __name__=='__main__':
    main()
