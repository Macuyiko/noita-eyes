from time import perf_counter


def bit_positions(bits):
    while bits:
        low=bits & -bits
        yield low.bit_length()-1
        bits^=low


def place(domains):
    owners=[-1]*len(domains)

    def augment(card,visited):
        for slot in bit_positions(domains[card]):
            if slot in visited:
                continue
            visited.add(slot)
            if owners[slot]<0 or augment(owners[slot],visited):
                owners[slot]=card
                return True
        return False

    for card in sorted(range(len(domains)),key=lambda c:domains[c].bit_count()):
        if not augment(card,set()):
            return None
    return owners


def narrow(domains,card,new):
    before=domains[card]
    supported=before & new
    if not supported:
        return False
    if supported==before:
        return True
    domains[card]=supported
    if supported & (supported-1):
        return True
    singles=[(card,supported)]
    while singles:
        source,slot=singles.pop()
        for c,poss in enumerate(domains):
            if c==source or not (poss&slot):
                continue
            rem=poss^slot
            if not rem:
                return False
            domains[c]=rem
            if not rem & (rem-1):
                singles.append((c,rem))
    return True


def fallback_length(row,start):
    if not start:
        return 0
    maximum=0
    for size in (2,3):
        phase={0:row[start-1]}
        for t,c in enumerate(row[start:],1):
            p=t%size
            if p in phase:
                if phase[p]!=c:
                    break
            elif c in phase.values():
                break
            phase[p]=c
            maximum=max(maximum,t)
    return maximum


def feasible_phases(mask):
    twice,thrice=mask&3,mask&28
    return twice in (1,2) or thrice in (4,8,16)


def solve(rows,steps,n=83,first_histories=None,node_cap=120000,seconds=12,residues=True):
    assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
    start_time=perf_counter()
    all_slots=(1<<n)-1
    symbols=[(0,1,2,3) for _ in range(n)]
    for shift in range(n):
        symbols[shift]=tuple(1<<((shift+j)%n) for j in range(4))
    forbidden=[all_slots^sum(v) for v in symbols]
    allowed_history=[]
    for p in range(len(rows)):
        support={}
        if first_histories is not None:
            for i,h in enumerate(first_histories):
                support[h[p]]=support.get(h[p],0)|(1<<i)
        allowed_history.append(support)
    universe=(1<<len(first_histories))-1 if first_histories is not None else 1
    fallback=[[fallback_length(row,start) for start in range(len(row))] for row in rows] if residues else []
    nodes=0
    farthest=0
    best_seen=None
    first_options=0
    answer=None

    def choices(panel,frontier,domains,known,alive):
        start,shift=frontier
        row=rows[panel]
        phase_slots=symbols[shift]
        normal=forbidden[shift]
        ordinary=domains.copy()
        residues_seen=known.get(shift,{}).copy()
        candidates=[]
        skip=fallback[panel][start] if residues else len(row)
        for t in range(start,len(row)):
            c=row[t]
            width=t-start
            subset=alive if start or first_histories is None else alive & allowed_history[panel].get(t,0)
            if subset:
                place_at=phase_slots[width%4]
                if ordinary[c]&place_at:
                    next_domains=ordinary.copy()
                    if narrow(next_domains,c,place_at):
                        candidates.append((t+1,(shift+steps[width%2])%n,t,next_domains,residues_seen.copy(),subset))
                if t==start and start and ordinary[c]&phase_slots[1] and ordinary[row[t-1]]&phase_slots[0]:
                    next_domains=ordinary.copy()
                    if narrow(next_domains,row[t-1],phase_slots[0]) and narrow(next_domains,c,phase_slots[1]):
                        candidates.append((t+1,(shift+steps[0])%n,t,next_domains,residues_seen.copy(),subset))
            if not narrow(ordinary,c,normal):
                return candidates
            if width>=skip:
                mask=residues_seen.get(c,0)|(1<<(width%2))|(4<<(width%3))
                if not feasible_phases(mask):
                    return candidates
                residues_seen[c]=mask
        subset=alive if start or first_histories is None else alive & allowed_history[panel].get(len(row),0)
        if subset:
            candidates.append((len(row),shift,None,ordinary,residues_seen,subset))
        return candidates

    def visit(front,domains,known,alive,paths):
        nonlocal nodes,farthest,best_seen,first_options,answer
        if nodes>=node_cap or (nodes&127)==0 and perf_counter()-start_time>=seconds:
            return 'UNKNOWN'
        nodes+=1
        extent=sum(t for t,_ in front)
        if extent>farthest:
            farthest=extent
            best_seen=[t for t,_ in front]
        viable=None
        for panel,(t,shift) in enumerate(front):
            if t==len(rows[panel]):
                continue
            options=choices(panel,front[panel],domains,known,alive)
            if not options:
                return 'EXHAUSTED'
            key=(len(options),t,panel)
            if viable is None or key<viable[0]:
                viable=(key,options)
        if viable is None:
            deck=place(domains)
            if deck is None:
                return 'EXHAUSTED'
            answer=dict(deck=deck,separators=[p.copy() for p in paths])
            return 'FIT'
        (count,_,panel),options=viable
        if nodes==1:
            first_options=count
        current_shift=front[panel][1]
        # Extend the highest-coverage option first. The branch order does
        # not change what an exhausted search has ruled out.
        options.sort(key=lambda q:q[0],reverse=True)
        for end,shift,boundary,next_domains,next_residues,subset in options:
            changed=front.copy()
            changed[panel]=(end,shift)
            branches=paths.copy()
            if boundary is not None:
                branches[panel]=paths[panel]+[boundary]
            state=known | {current_shift:next_residues}
            status=visit(changed,next_domains,state,subset,branches)
            if status!='EXHAUSTED':
                return status
        return 'EXHAUSTED'

    status=visit([(0,0) for _ in rows],[all_slots]*n,{},universe,[[] for _ in rows])
    result=dict(status=status,nodes=nodes,farthest=farthest,farthest_panel_prefixes=best_seen,
                initial_choices=first_options,seconds=perf_counter()-start_time)
    if answer:
        result.update(answer)
    return result


def separation_trace(row,root,steps):
    where={c:i for i,c in enumerate(root)}
    n=len(root)
    phase=0
    offset=0
    separators=[]
    ordinary=[]
    prev=None
    for t,c in enumerate(row):
        slot=(where[c]-offset)%n
        if slot<4:
            chosen=phase%4
            if prev is not None and (where[prev]-offset)%n==chosen:
                chosen=(chosen+1)%4
            if chosen!=slot:
                return None
            separators.append(t)
            offset=(offset+steps[phase%2])%n
            phase=0
        else:
            ordinary.append((t,phase,slot))
            phase+=1
        prev=c
    return separators,ordinary
