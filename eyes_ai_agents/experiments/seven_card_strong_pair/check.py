"""Independent rotation classes, action orders and complete DFS chart search."""
import collections,hashlib,itertools,json,math,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def order(p):
    unseen=set(range(len(p)));lengths=[]
    while unseen:
        start=min(unseen);x=start;n=0
        while x in unseen:unseen.remove(x);n+=1;x=p[x]
        assert x==start;lengths.append(n)
    return math.lcm(*lengths)
def signature(p):
    unseen=set(range(7));lengths=[]
    while unseen:
        orbit={min(unseen)};pending=list(orbit)
        for x in pending:
            y=p[x]
            if y not in orbit:orbit.add(y);pending.append(y)
        lengths.append(len(orbit));unseen-=orbit
    return tuple(sorted(lengths))
def connected(ms):
    edges=collections.defaultdict(set)
    for m in ms:
        for x,y in m.items():edges[x].add(y);edges[y].add(x)
    seen={77};todo={77}
    while todo:
        x=todo.pop();fresh=edges[x]-seen;todo|=fresh;seen|=fresh
    return seen
def search(ms,actions,areps,orders):
    ops=[]
    for m in ms:ops.extend([m,{v:k for k,v in m.items()}])
    inverse=[[p.index(x)for x in range(70)]for p in actions];summary=[];hits=set()
    for a in areps:
        pairs=0;roots=0
        for b in range(len(actions)):
            if orders[b]<4:continue
            fixed={r for r in range(70)if actions[b][actions[a][r]]==r}
            if not fixed or len(fixed)==70:continue
            pairs+=1;roots+=len(fixed);perms=[actions[a],inverse[a],actions[b],inverse[b]]
            for root in fixed:
                q={77:root};used={root};todo=[77];bad=False
                while todo and not bad:
                    x=todo.pop()
                    for op,m in enumerate(ops):
                        if x not in m:continue
                        y=m[x];z=perms[op][q[x]]
                        if y in q:
                            if q[y]!=z:bad=True;break
                        elif z in used:bad=True;break
                        else:q[y]=z;used.add(z);todo.append(y)
                if not bad:
                    assert set(q)==connected(ms);hits.add((a,b,root,tuple(sorted(q.items()))))
        summary.append(dict(A=a,pairs=pairs,roots=roots))
    return summary,hits
def saved_hits(rec):
    return {(h['A'],h['B'],h['root'],tuple(sorted((int(k),v)for k,v in h['chart'].items())))for h in rec['hits']}
def main():
    begin=time.monotonic();inp=json.loads((HERE/'inputs.json').read_bytes());rec=json.loads((HERE/'result.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=[]
    for a,s,e,b,t in [('E4',68,102,'W4',71),('W1',29,57,'E2',34)]:
        m={rows[a][i]:rows[b][t+i-s]for i in range(s,e)}
        assert all(m[rows[a][i]]==rows[b][t+i-s]for i in range(s,e));maps.append(m)
    assert maps==[{int(k):v for k,v in m.items()}for m in inp['maps']]and connected(maps)==set(inp['nodes'])and len(inp['nodes'])==23
    slots=list(map(tuple,inp['slots']));lookup={}
    for i,t in enumerate(slots):
        for r in (t,t[1:]+t[:1],t[2:]+t[:2]):assert r not in lookup;lookup[r]=i
    assert set(lookup)==set(itertools.permutations(range(7),3))and len(slots)==70
    perms=list(itertools.permutations(range(7)));actions=[]
    for p in perms:
        for flip in [0,1]:
            images=[]
            for s in slots:
                t=tuple(p[x]for x in s);images.append(lookup[t[::-1]if flip else t])
            actions.append(images)
    assert digest(actions)==inp['actions_sha256']and len({tuple(p)for p in actions})==10080
    orders=[order(p)for p in actions];representatives={}
    for i,p in enumerate(perms):
        for flip in [0,1]:representatives.setdefault((signature(p),flip),2*i+flip)
    areps=sorted(a for a in representatives.values()if orders[a]>=7);assert areps==inp['Areps']and len(areps)==7
    sourcehits=[]
    for src,f in zip(inp['sources'],rec['sources'],strict=True):
        q={int(k):v for k,v in src['chart'].items()};ms=[{int(k):v for k,v in m.items()}for m in src['maps']]
        assert sorted(q.values())==list(range(70))and digest(dict(chart=q,generators=src['generators']))==src['key_sha256']
        assert ms[1][ms[0][77]]==77
        for m,g in zip(ms,src['generators']):assert all(q[y]==actions[g][q[x]]for x,y in m.items())
        counts,hits=search(ms,actions,areps,orders)
        assert f['complete']and counts==f['counts']and hits==saved_hits(f)and len(hits)==len(f['hits'])>0;sourcehits.append(len(hits))
    counts,hits=search(maps,actions,areps,orders);actual=rec['actual']
    assert actual['complete']and counts==actual['counts']and hits==saved_hits(actual)and len(hits)==len(actual['hits'])
    first=actual['hits'][0];key=dict(A=first['A'],B=first['B'],root=first['root'],chart={int(k):v for k,v in first['chart'].items()})
    frozen=dict(key=key,key_sha256=digest(key),scope='23-label H3/H5 component only; not complete83-label or physical key')
    (HERE/'first_witness.json').write_text(json.dumps(frozen,indent=2)+'\n')
    modes=collections.Counter((h[0]%2,h[1]%2)for h in hits)
    report=dict(passed=True,actions=10080,Areps=7,pairs=sum(c['pairs']for c in counts),roots=sum(c['roots']for c in counts),
        source_hits=sourcehits,actual_hits=len(hits),flip_counts={str(k):v for k,v in sorted(modes.items())},first_key_sha256=digest(key),
        result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
