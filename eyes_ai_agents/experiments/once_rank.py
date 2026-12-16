from fresh_clock import *
D=json.loads(C.read_bytes())['full']
Z=Path(__file__)
eq=[(u,v) for u,v,_,r in ties(D) if r]
sha=lambda b:hashlib.sha256(b).hexdigest()
def screen(events,trace=False):
    # nodes are the read positions. Each edge represents a known additive difference.
    node={};groups=defaultdict(list);edges=[];flags=set()
    for k,t in events.items():
        for i,c in enumerate(D[k]):
            v=k,i
            node[v]=(t if i>t else -1,c,i%83)
            groups[node[v][:2]].append(v)
            if i==t:flags.add(v)
    for us in groups.values():
        u=us[0]
        for v in us[1:]:edges.append((u,v,u[1]-v[1]))
    for u,v in eq:
        if u in node and v in node:edges.append((u,v,0))
    origin='T';bad='X'
    for u in flags:edges.append((origin,u,0))
    adj=defaultdict(list)
    for v in node:adj[v]
    for u,v,d in edges:
        adj[u].append((v,d));adj[v].append((u,-d))
    # Each component containing an ordinary read one above any other read
    # must identify the upper head with X. Merge all such components.
    merged={};found=False
    def validate(pos):
        used={}
        h=set(pos.values())
        for v,w in pos.items():
            if v==origin:continue
            if origin in pos and (w==pos[origin])!=(v in flags):return 'trigger'
            a,c,t=node[v];key=a,(w+t)%83
            if used.setdefault(key,c)!=c:return 'collision'
        return None
    seen=set()
    for u in adj:
        if u in seen:continue
        pos={u:0};q=[u]
        for v in q:
            for w,d in adj[v]:
                z=(pos[v]+d)%83
                if w in pos:
                    if pos[w]!=z:return 'cycle'
                else:pos[w]=z;q.append(w)
        seen.update(q)
        err=validate(pos)
        if err:return err
        h=set(pos.values())
        risk={w for v,w in pos.items() if v!=origin and v not in flags and (w-1)%83 in h}
        if len(risk)>1:return 'two'
        if risk:
            x=next(iter(risk))
            for v,w in pos.items():merged[v]=(w-x)%83
            found=True
    if merged:
        err=validate(merged)
        if err:return 'joined '+err
        h=set(merged.values())
        if any(w and v!=origin and v not in flags and (w-1)%83 in h for v,w in merged.items()):return 'joined two'
    return merged if trace else 'ok'
def scan(k,l):
    r=[];counts=Counter()
    for a,b in itertools.product(range(len(D[k])+1),range(len(D[l])+1)):
        z=screen({k:a,l:b});counts[z]+=1
        if z=='ok':r.append((a,b))
    print(k,l,counts,r[:15],flush=True)
    return r
if __name__=='__main__':
    r=scan('W1','E2')
    Z.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in [Z,C,Z.with_name('fresh_clock.py')]},coordinates='raw0 full W1 E2, 47 links, t=len means no event',results=r))+'\n')
