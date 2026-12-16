import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def advance(states,heads,emit,n,d,s):
    out=set()
    if emit:
        for q in states:
            if q in heads:out.add((q+d+s)%n)
    else:
        for q in states:
            h=(q-d)%n
            if h!=q and h in heads:out.add((h+s)%n)
            forbidden=int(q in heads)+int(h!=q and h in heads)
            if len(heads)>forbidden:out.add((q+s)%n)
    return out
def domains(row,card,param,known):
    n,d,s,k=param;states=set(range(n));trace=[states]
    for t,c in enumerate(row):
        heads={known[t]}if t in known else set(range(n if t==0 else k))
        states=advance(states,heads,c==card,n,d,s);trace.append(states)
    return trace
def mask(states):return sum(1<<q for q in states)
def scan(rows,param,known,source_positions=None):
    n,d,s,k=param;hasher=hashlib.sha256();failures=[];certificate=None;traces={};count=0
    for i,row in enumerate(rows):
      for card in range(n):
        trace=domains(row,card,param,known[i]);traces[i,card]=trace;count+=len(trace)
        for t,states in enumerate(trace):
            hasher.update(mask(states).to_bytes((n+7)//8,'little'))
            if source_positions is not None:assert source_positions[i][t][card]in states
        failure=next((t-1 for t,states in enumerate(trace)if not states),None)
        if failure is not None:
            failures.append([i,card,failure]);token=(failure,i,card)
            if certificate is None or token<tuple(certificate['order']):
                certificate=dict(order=list(token),panel=i,card=card,first_empty_raw=failure,
                                 position_sets=[sorted(v)for v in trace[:failure+2]])
    return dict(status='PROJECTED_IMPOSSIBLE'if failures else'PROJECTED_VIABLE',parameter=param,
                failed_panel_card_pairs=failures,certificate=certificate,forward_domains_sha256=hasher.hexdigest(),domain_count=count),traces
