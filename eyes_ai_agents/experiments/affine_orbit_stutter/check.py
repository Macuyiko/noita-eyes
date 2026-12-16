import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes())
for field,path in [('corpus_sha256',ROOT/'data/corpus.json'),('prior_sha256',ROOT/'experiments/independent_read_heads/result.json'),('archive_sha256',Path('C:/Users/Seppe/Desktop/eyes/GAK_SOLVER_HANDOFF.md')),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md')]:assert sha(path.read_bytes())==r[field]
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
windows=[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'W4',71,34]];stutter=['E1',33,'W1',33,17]
assert r['primary_windows']==windows and r['stutter_window']==stutter

def verify(data,rec):
    parent=list(range(83))
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    def source(window):
        na,a,nb,b,n=window;pairs=[[t,data[na][a+t],data[nb][b+t]] for t in range(n)];f={};g={}
        for _,x,y in pairs:assert f.setdefault(x,y)==y and g.setdefault(y,x)==x
        return pairs,f
    for window,m in zip(windows,rec['primary_maps']):
        pairs,f=source(window);assert pairs==m['pairs'] and f=={int(k):v for k,v in m['mapping'].items()}
        for _,x,y in pairs:parent[root(x)]=root(y)
    components={}
    for c in range(83):components.setdefault(root(c),[]).append(c)
    components=sorted(components.values());assert components==rec['components']
    biggest=max(components,key=len);assert biggest==rec['largest_component'] and len(biggest)==68
    pairs,f=source(stutter);assert pairs==rec['stutter']['pairs'] and f=={int(k):v for k,v in rec['stutter']['mapping'].items()}
    fixed=sorted(x for x in f if f[x]==x and x in biggest)
    moved=sorted([x,f[x]] for x in f if f[x]!=x and x in biggest and f[x] in biggest)
    assert fixed==rec['fixed_in_component'] and moved==rec['moved_in_component']
    assert rec['status']=='CERTIFICATE' and rec['witness']==dict(fixed=fixed[:2],moved=moved[0])
    x,y=rec['witness']['fixed'];z,w=rec['witness']['moved']
    assert x!=y and z!=w and {x,y,z,w}<=set(biggest) and f[x]==x and f[y]==y and f[z]==w
    return len(fixed),len(moved)

assert verify(rows,r['actual'])==(8,4)
assert r['actual']['witness']==dict(fixed=[13,19],moved=[26,20])
assert rows['E1'][46]==rows['W1'][46]==13 and rows['E1'][44]==rows['W1'][44]==19
assert rows['E1'][36]==26 and rows['W1'][36]==20
rng=random.Random(306001);assert len(r['controls'])==16
for i,c in enumerate(r['controls']):
    q=list(range(83));rng.shuffle(q);assert c['index']==i and c['key']==q and c['key_sha256']==sha(dump(q))
    data={name:[q[v] for v in row] for name,row in rows.items()};assert c['input_sha256']==sha(dump(data))
    assert verify(data,c['result'])==(8,4)
tiny=0
for case in r['fixtures']['cases']:
    p=case['p'];q=case['relabel'];assert sorted(q)==list(range(p));count=0
    for a in range(1,p):
        for b in range(p):
            f=[(a*x+b)%p for x in range(p)]
            recovered_b=f[0];recovered_a=(f[1]-f[0])%p;assert (a,b)==(recovered_a,recovered_b)
            fixed=[x for x in range(p) if f[x]==x];assert len(fixed)<=1 or (a,b)==(1,0)
            conjugate={q[x]:q[f[x]] for x in range(p)};assert sum(x==y for x,y in conjugate.items())==len(fixed)
            count+=1
    assert count==case['affine_maps'];tiny+=count
damaged=r['fixtures']['damaged'];assert damaged==[0,1,3,2,4]
assert not any(all(damaged[x]==(a*x+b)%5 for x in range(5)) for a in range(1,5) for b in range(5))
out=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),affine_tiny_maps=tiny,actual_witness=r['actual']['witness'],source_coordinates=dict(fixed13=['E1[46]','W1[46]'],fixed19=['E1[44]','W1[44]'],moved26to20=['E1[36]','W1[36]']),global_invariance_controls=16,scope='Onlyscalar-affineaction-on-commonorbit PLUS fouralignmentpremises; noactualcipher-familyidentification')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
