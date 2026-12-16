"""Conditional aligned-copy map tests. No assumption of arithmetic on labels."""
import json, hashlib, itertools
from pathlib import Path
from collections import Counter
src=Path('data/corpus.json')
data=json.loads(src.read_bytes())['full']
copies=dict(A=('W1',34),B=('E2',39),C=('W1',64),D=('E2',74),
            X=('E4',68),Y=('W4',71),Z=('E5',69))
def pos(a,t):
    p,i=copies[a]
    return p,i+t
def ct(a,t):
    p,i=pos(a,t)
    return data[p][i]
def rows(bounds):
    result=[]
    for ab,(lo,hi) in bounds.items():
        a,b=ab
        pairs=[(ct(a,t),ct(b,t)) for t in range(lo,hi)]
        for t,(x,y) in enumerate(pairs,lo):
            result.append((a,b,t,x,y,pairs.count((x,y))))
    return result
def components(edges):
    groups={}
    for a,b,t,x,y,n in edges:
        u,v=(a,x),(b,y)
        g=groups.get(u,{u}) | groups.get(v,{v})
        for z in g:groups[z]=g
    return groups
def legal(g):
    return all(len(set(a for a,x in v))==len(v) for v in g.values())
def predict(g,a,x,b):
    if not legal(g):return 'inconsistent'
    return dict(g.get((a,x),())).get(b,'open')
def test(bounds):
    edges=rows(bounds)
    scores=Counter()
    calls=[]
    for a,b,t,x,y,n in edges:
        if a+b in ('XZ','YZ'):continue
        for u,v,r,s in [(a,b,x,y),(b,a,y,x)]:
            mask=pos(v,t)
            train=[e for e in edges if mask not in (pos(e[0],e[2]),pos(e[1],e[2]))]
            solo=predict(components([e for e in train if e[:2]==(a,b)]),u,r,v)
            joint=predict(components(train),u,r,v)
            def grade(z):return z if isinstance(z,str) else 'hit' if z==s else 'miss'
            scores[' '.join(['repeat' if n>1 else 'single',grade(solo),grade(joint)])]+=1
            if solo=='open' and type(joint)==int:
                other=predict(components([e for e in train if e[:2]!=(a,b)]),u,r,v)
                blind=predict(components([e for e in train if e[2]!=t]),u,r,v)
                calls.append(dict(source=pos(u,t),target=mask,guess=joint,actual=s,
                                  excluding_tested_map=other,excluding_column=blind))
    return dict(counts=dict(scores),new=calls)
full={'AB':(-5,23),'AC':(-1,32),'CD':(-4,23),'BD':(0,32)}
late={'XY':(0,34),'XZ':(0,30),'YZ':(0,30)}
core={}
for ab,span in full.items():
    ts=[t for a,b,t,x,y,n in rows({ab:span}) if n>1]
    core[ab]=(min(ts),max(ts)+1)
def sweep():
    # Minimal trims only. Larger deletions can never restore an inconsistency.
    valid=[]
    for cost in range(1,1+sum(h-l-(core[k][1]-core[k][0]) for k,(l,h) in full.items())):
        for cuts in itertools.product(*[[(i,j) for i in range(core[k][0]-l+1)
                  for j in range(h-core[k][1]+1)] for k,(l,h) in full.items()]):
            if sum(i+j for i,j in cuts)!=cost:continue
            if any(all(i>=x and j>=y for (i,j),(x,y) in zip(cuts,old)) for old in valid):continue
            bounds={k:(l+i,h-j) for (k,(l,h)),(i,j) in zip(full.items(),cuts)}
            if legal(components(rows(bounds))):valid.append(cuts)
    return [{k:[i,j] for k,(i,j) in zip(full,v) if i+j} for v in valid]
assert predict(components([('A','C',0,1,2,1),('C','D',0,2,3,1),('B','D',0,4,3,1)]),'A',1,'B')==4
assert not legal(components(rows(full)))
out=dict(corpus_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),coordinates='raw zero-based header included, half-open relative to copies',copies=copies,full=full,core=core,late=late,minimal_trims_left_right=sweep(),tests={})
for k,bounds in [('full',full),('core',core),('153',dict(full,AC=(0,32))),('late',late)]:
    out['tests'][k]=test(bounds)
out["charts"]=[]
for trim in out['minimal_trims_left_right']:
    bounds={k:(l+trim.get(k,(0,0))[0],h-trim.get(k,(0,0))[1]) for k,(l,h) in full.items()}
    g=components(rows(bounds))
    blocks=sorted(set(tuple(sorted(v)) for v in g.values()))
    assert legal(g) and len(blocks)<=83
    charts={}
    for c in "ABCD":
        fixed={i:dict(block)[c] for i,block in enumerate(blocks) if c in dict(block)}
        free=iter(sorted(set(range(83))-set(fixed.values())))
        charts[c]=[fixed[i] if i in fixed else next(free) for i in range(83)]
        assert sorted(charts[c])==list(range(83))
    assert all(charts[a].index(x)==charts[b].index(y) for a,b,t,x,y,n in rows(bounds))
    out["charts"].append(dict(trim=trim,charts=charts,sha256=hashlib.sha256(json.dumps(charts,sort_keys=True).encode()).hexdigest()))
for k,v in out["tests"].items():print(k,v["new"])
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))
