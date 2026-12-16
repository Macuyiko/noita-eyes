import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
PRIMARY=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]
STUTTER=('E1',33,'W1',33,17)

def partial(rows,window):
    na,a,nb,b,n=window;f={};back={};pairs=[]
    for t in range(n):
        x,y=rows[na][a+t],rows[nb][b+t]
        if (x in f and f[x]!=y) or (y in back and back[y]!=x):return None
        f[x]=y;back[y]=x;pairs.append([t,x,y])
    return dict(mapping=f,pairs=pairs)

def inspect(rows):
    maps=[partial(rows,w) for w in PRIMARY];s=partial(rows,STUTTER)
    if any(x is None for x in maps) or s is None:return dict(status='NO_CERTIFICATE_NONISOMORPH')
    adjacency={i:set() for i in range(83)}
    for m in maps:
        for x,y in m['mapping'].items():adjacency[x].add(y);adjacency[y].add(x)
    unseen=set(range(83));components=[]
    while unseen:
        seen=set();todo=[min(unseen)]
        while todo:
            x=todo.pop()
            if x not in seen:seen.add(x);todo.extend(adjacency[x]-seen)
        components.append(sorted(seen));unseen-=seen
    largest=max(components,key=len);f=s['mapping']
    fixed=sorted(x for x,y in f.items() if x==y and x in largest)
    moved=sorted([x,y] for x,y in f.items() if x!=y and x in largest and y in largest)
    status='CERTIFICATE' if len(largest)==68 and len(fixed)>=2 and moved else 'NO_CERTIFICATE'
    witness=dict(fixed=fixed[:2],moved=moved[0]) if status=='CERTIFICATE' else None
    return dict(status=status,primary_maps=maps,stutter=s,components=sorted(components),largest_component=largest,fixed_in_component=fixed,moved_in_component=moved,witness=witness)

def tiny():
    rng=random.Random(306100);counts=[]
    for p in (3,5,7,11):
        q=list(range(p));rng.shuffle(q);tested=0
        for a in range(1,p):
            for b in range(p):
                f=[(a*x+b)%p for x in range(p)];fixed=[x for x in range(p) if f[x]==x]
                assert len(fixed)<2 or f==list(range(p))
                g=[0]*p
                for x in range(p):g[q[x]]=q[f[x]]
                assert sum(g[x]==x for x in range(p))==len(fixed);tested+=1
        counts.append(dict(p=p,affine_maps=tested,relabel=q))
    damaged=[0,1,3,2,4]
    assert sum(x==y for x,y in enumerate(damaged))>=2 and any(x!=y for x,y in enumerate(damaged))
    assert not any(all((a*x+b)%5==damaged[x] for x in range(5)) for a in range(1,5) for b in range(5))
    return dict(cases=counts,damaged=damaged)

def main():
    fixtures=tiny();cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full']
    assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
    actual=inspect(rows);rng=random.Random(306001);controls=[]
    for i in range(16):
        q=list(range(83));rng.shuffle(q);renamed={name:[q[x] for x in row] for name,row in rows.items()};result=inspect(renamed)
        assert result['status']==actual['status']
        if actual['status']=='CERTIFICATE':
            assert set(result['largest_component'])=={q[x] for x in actual['largest_component']}
            assert set(result['fixed_in_component'])=={q[x] for x in actual['fixed_in_component']}
        controls.append(dict(index=i,key=q,key_sha256=sha(dump(q)),input_sha256=sha(dump(renamed)),result=result))
    prior=ROOT/'experiments/independent_read_heads/result.json';archive=Path('C:/Users/Seppe/Desktop/eyes/GAK_SOLVER_HANDOFF.md')
    out=dict(corpus_sha256=sha(cb),prior_sha256=sha(prior.read_bytes()),archive_sha256=sha(archive.read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),primary_windows=PRIMARY,stutter_window=STUTTER,fixtures=fixtures,actual=actual,controls=controls)
    (P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(status=actual['status'],fixed=actual.get('fixed_in_component'),moved=actual.get('moved_in_component'),witness=actual.get('witness'),controls=16)))
if __name__=='__main__':main()
