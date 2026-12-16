import hashlib
import itertools
import json
import math
import random
from pathlib import Path

p=Path(__file__).resolve().parent;root=p.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((p/'result.json').read_text());c=json.loads((root/'data/corpus.json').read_text())['full']
assert r['input_sha256']==sha(root/'data/corpus.json') and r['code_sha256']==sha(p/'run.py') and r['plan_sha256']==sha(p/'PLAN.md')
W=[('E2',40,'E2',75,31),('E4',58,'E5',59,32),('E4',69,'W4',72,33)]
assert r['windows']==[list(x) for x in W] and sum(map(len,c.values()))==1036
def ownership(raw,u):
    initial=[u]+[x for x in range(83) if x!=u];deck=initial.copy();out=[]
    for i,x in enumerate(raw):
        slot=deck.index(x)
        if i:assert slot>0;out.append(initial[slot])
        deck[0],deck[slot]=deck[slot],deck[0]
    return out
def edges(data,u):
    s={n:ownership(a,u) for n,a in data.items()}
    return [[s[an][i+k-1],s[bn][j+k-1],j-i,an,i+k,bn,j+k] for an,i,bn,j,L in W for k in range(L)]
def components(edge_list,cap):
    vertices=sorted({v for e in edge_list for v in e[:2]});remaining=set(vertices);out=[]
    while remaining:
        root=min(remaining);potential={root:0};stack=[root]
        while stack:
            x=stack.pop()
            for a,b,w,*_ in edge_list:
                if a==x and b not in potential:potential[b]=potential[x]+w;stack.append(b)
                if b==x and a not in potential:potential[a]=potential[x]-w;stack.append(a)
        remaining-=potential.keys();gcd=0
        for a,b,w,*_ in edge_list:
            if a in potential:gcd=math.gcd(gcd,potential[a]+w-potential[b])
        allowed=[]
        for L in range(1,cap+1):
            if gcd and gcd%L:continue
            residues=[v%L for v in potential.values()]
            if all(residues[i]!=residues[j] for i in range(len(residues)) for j in range(i)):allowed.append(L)
        out.append(dict(nodes=frozenset(potential),gcd=gcd,allowed=allowed,potential=potential))
    return out
def compatible(G,es):
    for x,y,w,*_ in es:
        z=x
        for _ in range(w):z=G[z]
        if z!=y:return False
    return True
# Exhaustive tiny permutation oracles for arbitrary generated constraints.
rng=random.Random(237999);oracle_cases=0;oracle_sat=0
for n in range(2,6):
    perms=list(itertools.permutations(range(n)))
    for j in range(64):
        G=rng.choice(perms)
        if j<32:
            es=[]
            for _ in range(7):
                x=rng.randrange(n);w=rng.choice([1,3,35]);y=x
                for _ in range(w):y=G[y]
                es.append([x,y,w])
        else:es=[[rng.randrange(n),rng.randrange(n),rng.choice([1,3,35])] for _ in range(7)]
        exists=any(compatible(g,es) for g in perms)
        excluded=any(not z['allowed'] for z in components(es,n))
        assert not (excluded and exists)
        oracle_cases+=1;oracle_sat+=exists
assert any(not z['allowed'] for z in components([[0,1,1],[1,0,1],[0,0,3]],82))
assert components([[0,1,1],[1,2,1],[2,0,1]],82)[0]['allowed']==[3]
gcd_one_heads=[]
for image,data in [('actual',c),('affine_control',{n:[(17*x+9)%83 for x in a] for n,a in c.items()})]:
    assert len(r[image])==83
    for u,record in enumerate(r[image]):
        es=edges(data,u);assert es==record['edges'] and record['u']==u and len(es)==96
        fresh=components(es,82)
        old={frozenset(x for x,d in z['potentials']):z for z in record['components']}
        assert len(old)==len(fresh)
        for z in fresh:
            q=old[z['nodes']];assert z['gcd']==q['gcd'] and z['allowed']==q['allowed_lengths']
        assert any(not z['allowed'] for z in fresh) and record['status']=='EXCLUDED'
        # Stronger post-evaluation certificate: every head has distinct nodes
        # in a gcd1 component, so no finite cycle can satisfy these edges.
        assert any(z['gcd']==1 and len(z['nodes'])>1 for z in fresh)
        if image=='actual':gcd_one_heads.append(u)
assert len(r['plants'])==32
for plant in r['plants']:
    C,R,S=plant['C'],plant['R'],plant['S'];assert plant['u']==C[0]
    assert sorted(C)==list(range(83)) and sorted(R)==list(range(82)) and len(set(S))==30
    for an,i,bn,j,L in W:assert plant['words'][an][i-1:i+L-1]==plant['words'][bn][j-1:j+L-1]
    for name,raw in plant['rows'].items():
        positions=[C.index(x) for x in range(83)];h=raw[0];old=C[0]
        slot=positions[h];positions[h]=0;positions[old]=slot
        for s,wanted in zip(plant['words'][name],raw[1:]):
            rank=s+1;card=positions.index(rank);top=positions.index(0)
            assert card==wanted;positions[card]=0;positions[top]=rank
            positions=[0 if q==0 else 1+R[q-1] for q in positions]
    es=edges(plant['rows'],plant['u']);G=dict(plant['H'])
    assert G=={C[1+i]:C[1+R.index(i)] for i in range(82)}
    assert compatible(G,es)
    for z in components(es,82):
        x=next(iter(z['nodes']));v=G[x];L=1
        while v!=x:v=G[v];L+=1
        assert L in z['allowed']
out=dict(status='PASS',result_sha256=sha(p/'result.json'),audit_code_sha256=sha(Path(__file__)),
         heads_checked=83,weighted_constraints_per_head=96,gcd_one_contradiction_heads=gcd_one_heads,
         plants_checked=32,tiny_oracle_cases=oracle_cases,tiny_oracle_sat=oracle_sat,
         timing_note='Additional tiny oracles performed during post-target independent audit; physical plants and basic fixtures preceded target')
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
