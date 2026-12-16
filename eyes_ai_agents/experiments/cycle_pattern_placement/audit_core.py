"""Independent direct-permutation certificate checker; no search import."""
def masks(times,lengths):
    perm=[];at=0
    for size in lengths:
        perm.extend(list(range(at+1,at+size))+[at]);at+=size
    table=[]
    for ts in times:
        row=[]
        for slot in range(at):
            p=slot; orbit=[p]
            for _ in range(max(ts,default=0)):p=perm[p];orbit.append(p)
            mask=0
            for t in ts:mask|=1<<orbit[t]
            row.append(mask)
        table.append(row)
    return table

def integers(mask):return [p for p in range(mask.bit_length()) if mask>>p&1]

def validate(result,times,lengths,cap,limits):
    m=sum(lengths);patterns=masks(times,lengths);allslots=(1<<m)-1
    cycles=[];at=0
    for size in lengths:cycles.append(set(range(at,at+size)));at+=size
    assert 0<=result['tests']<=limits['tests'] and 0<=result['states']<=limits['states']
    nodes=result['nodes']
    for index,node in enumerate(nodes):
        rem=int(node['remaining'],16);used=int(node['used'],16);support=int(node['support'],16)
        assert rem&~allslots==used&~allslots==support&~allslots==0
        assert rem.bit_count()+used.bit_count()==m and support.bit_count()<=cap
        def domain(x):return {p for p in range(m) if not used>>p&1 and (support|patterns[x][p]).bit_count()<=cap}
        kind=node['kind'];c=node['token']
        if kind=='empty':assert rem>>c&1 and not domain(c) and node['children']==[]
        elif kind=='hall':
            witness=node['hall'];left=witness['tokens'];right=witness['slots']
            assert left and len(left)==len(set(left)) and all(rem>>x&1 for x in left)
            union=set().union(*(domain(x) for x in left))
            assert set(right)==union and len(right)==len(set(right)) and len(right)<len(left) and node['children']==[]
        else:
            assert kind=='branch' and rem>>c&1
            full=domain(c);allowed=set();empty_by_size={}
            for cycle in cycles:
                if any(used>>p&1 for p in cycle):allowed.update(full&cycle)
                else:empty_by_size.setdefault(len(cycle),[]).append(cycle)
            for group in empty_by_size.values():
                rep=min(min(cycle) for cycle in group)
                if rep in full:allowed.add(rep)
            assert len(node['children'])==len(allowed) and {p for p,_ in node['children']}==allowed
            for p,child in node['children']:
                assert 0<=child<index;sub=nodes[child]
                assert int(sub['remaining'],16)==rem^(1<<c)
                assert int(sub['used'],16)==used|(1<<p)
                assert int(sub['support'],16)==support|patterns[c][p]
    status=result['status']
    if status=='SAT':
        q=result['q'];assert sorted(q)==list(range(m));support=0
        for x,p in enumerate(q):support|=patterns[x][p]
        assert integers(support)==result['support'] and support.bit_count()<=cap
    elif status=='UNSAT':
        root=nodes[result['root']]
        assert int(root['remaining'],16)==allslots and int(root['used'],16)==int(root['support'],16)==0
    else:assert status=='UNKNOWN' and result['limit'] in ('PATTERN_TEST_CAP','STATE_CAP','SOFT_TIME') and result['root'] is None
    return True
