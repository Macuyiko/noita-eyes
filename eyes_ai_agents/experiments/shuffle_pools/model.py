"""All-valid-pool enumeration and a rational necessary pool-count bound."""
from fractions import Fraction
import hashlib,json,time
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def phase(sequence,size):
    for offset in range(size):
        prefix=sequence[:offset]
        if len(set(prefix))<len(prefix):continue
        good=True
        for start in range(offset,len(sequence),size):
            block=sequence[start:start+size]
            if len(set(block))<len(block):good=False;break
        if good:return offset
    return None
def status(rows,pool):
    labels=set(pool);phases=[]
    for panel,row in enumerate(rows):
        projected=[c for c in row if c in labels];offset=phase(projected,len(pool))
        if offset is None:return False,panel
        phases.append(offset)
    return True,phases
def enumerate_pools(rows,universe=None,node_cap=200000,time_cap=10.):
    started=time.monotonic();universe=sorted(set(sum(rows,[]))) if universe is None else sorted(universe);adj={c:set() for c in universe};pairs={}
    for i,a in enumerate(universe):
        for b in universe[i+1:]:
            valid,proof=status(rows,[a,b])
            if valid:adj[a].add(b);adj[b].add(a);pairs[a,b]=proof
    nodes=[];valid_pools=[];observed_max={c:1 for c in universe};reason=None
    class Stop(Exception):pass
    def visit(prefix,candidates):
        nonlocal reason
        for i,c in enumerate(candidates):
            if len(nodes)>=node_cap:reason='NODE_LIMIT';raise Stop()
            if time_cap is not None and time.monotonic()-started>=time_cap:reason='TIME_LIMIT';raise Stop()
            pool=prefix+[c]
            if len(pool)==1:valid,proof=True,[0]*len(rows)
            elif len(pool)==2:valid,proof=True,pairs[tuple(pool)]
            else:valid,proof=status(rows,pool)
            record=dict(pool=pool,valid=valid)
            if valid:
                record['phases']=proof;valid_pools.append(pool)
                for v in pool:observed_max[v]=max(observed_max[v],len(pool))
            else:record['bad_panel']=proof
            nodes.append(record)
            if valid:visit(pool,[d for d in candidates[i+1:] if d in adj[c]])
    try:visit([],universe)
    except Stop:pass
    elapsed=time.monotonic()-started
    if time_cap is not None and elapsed>time_cap:reason='TIME_LIMIT'
    complete=reason is None;fraction=None;bound=None;maxima=None
    if complete:
        maxima=[observed_max[c] for c in universe];total=sum((Fraction(1,m) for m in maxima),Fraction(0));fraction=[total.numerator,total.denominator];bound=(total.numerator+total.denominator-1)//total.denominator
    return dict(complete=complete,stop_reason=reason,universe=universe,pair_neighbors={str(c):sorted(adj[c]) for c in universe},nodes=nodes,node_count=len(nodes),valid_pool_count=len(valid_pools),valid_family_sha256=digest(valid_pools),maxima=maxima,dual_fraction=fraction,integer_lower_bound=bound,conclusion=('EXCLUDES_K_LE_30' if fraction[0]>30*fraction[1] else 'UNKNOWN_FOR_CAP30') if complete else 'UNKNOWN_INCOMPLETE',node_cap=node_cap,time_cap=time_cap,seconds=elapsed)
