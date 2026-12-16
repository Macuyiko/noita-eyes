from ortools.sat.python import cp_model

from centre import boundary, reverse_move
from run import action, sha, trace


def solve_centre(rows,chart,cut,seconds,workers,log=None,hint=None,h1=False,support=None,domains=None,actors=None,opening=(),runs=(),gap=(),objective_range=(0,4)):
    prefix=rows[0][:cut]
    assert all(row[:cut]==prefix for row in rows)
    limbs=[prefix[::-1],*[r[cut:] for r in rows]]
    n=1+2*len(chart)
    m=cp_model.CpModel()

    def fresh(tag,cards):
        return {c:m.new_int_var(0,n-1,f'p{tag}_{c}') for c in sorted(set(cards))}

    def narrow(variables,path):
        if domains is not None:
            positions=domains[tuple(path)]
            for card,var in variables.items():
                legal=positions[card].nonzero()[0].tolist()
                m.add_linear_expression_in_domain(var,cp_model.Domain.from_values(legal))

    root=fresh('centre',[c for limb in limbs for c in limb])
    narrow(root,prefix)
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
    measured={}
    check_starts={lo for lo,_ in runs}
    check_starts.update(t+1 for t in gap)
    for arm,limb in enumerate(limbs):
        backward=arm==0
        source=root
        suggested=pivot_hint
        operations=[]
        for t,c in enumerate(limb):
            if arm in (1,2) and cut+t in check_starts:
                measured[arm,cut+t]=source
            u=m.new_int_var(0,len(chart)-1,f'u{arm}_{t}')
            if actors is not None:
                path=prefix[:cut-t] if backward else rows[arm-1][:cut+t+1]
                allowed=actors[tuple(path)].nonzero()[0].tolist()
                m.add_linear_expression_in_domain(u,cp_model.Domain.from_values(allowed))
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
            path=prefix[:cut-t-1] if backward else rows[arm-1][:cut+t+1]
            narrow(target,path)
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
    assert len(opening)<=cut
    for u,actor in zip(full_ops[0],opening):
        m.add(u==actor)
    for lo,hi in runs:
        pairs=set(zip(rows[0][lo:hi],rows[1][lo:hi]))
        assert len(pairs)==len({a for a,_ in pairs})==len({b for _,b in pairs})
        for a,b in sorted(pairs):
            m.add(measured[1,lo][a]==measured[2,lo][b])
        for a,b in zip(full_ops[0][lo:hi],full_ops[1][lo:hi]):
            m.add(a==b)
    flags={}
    for t in gap:
        flag=m.new_bool_var(f'gap_tie_{t}')
        m.add(full_ops[0][t]==full_ops[1][t]).only_enforce_if(flag)
        m.add(full_ops[0][t]!=full_ops[1][t]).only_enforce_if(~flag)
        flags[t]=flag
    for lo in sorted(check_starts):
        for t in range(lo,runs[-1][1]):
            active=[v for j,v in flags.items() if lo<=j<=t]
            if active:
                a,b=rows[0][t],rows[1][t]
                m.add(measured[1,lo][a]==measured[2,lo][b]).only_enforce_if(active)
    score=sum(flags.values())
    m.add_linear_constraint(score,*objective_range)
    m.maximize(score)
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
                conflicts=solver.num_conflicts,cut=cut,hints=hint_count,return_clauses=len(seen),h1=h1,
                objective_upper_bound=solver.best_objective_bound)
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
        matched=[j+1 for j,v in flags.items() if solver.value(v)]
        result.update(deck=start,pivot_deck=pivot,heads=heads,shared_gap_raw=matched,
                      objective=int(solver.objective_value))
    return result



