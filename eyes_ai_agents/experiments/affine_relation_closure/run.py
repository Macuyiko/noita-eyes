import hashlib,itertools,json,random,sys,time
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;ROOT=H.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.affine_relation_closure.algebra import rref,intersection,closure
WINDOWS=[('E2',39,71,'E2',74,106),('E4',57,90,'E5',58,91),('E4',68,102,'W4',71,105),('E1',33,50,'W1',33,50)]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extract(rows):
    out=[]
    for a,s,e,b,t,u in WINDOWS:
        m={};rev={}
        for x,y in zip(rows[a][s:e],rows[b][t:u]):
            assert m.get(x,y)==y and rev.get(y,x)==x;m[x]=y;rev[y]=x
        out.append(m)
    return out
def components(maps):
    adj={i:set() for i in range(83)}
    for m in maps:
        for x,y in m.items():adj[x].add(y);adj[y].add(x)
    out=[];seen=set()
    for x in range(83):
        if x in seen:continue
        part={x};todo=[x];seen.add(x)
        while todo:
            for y in adj[todo.pop()]:
                if y not in seen:seen.add(y);part.add(y);todo.append(y)
        out.append(sorted(part))
    return sorted(out,key=lambda x:(-len(x),x))
def array_maps(maps,labels):
    inv={v:i for i,v in enumerate(labels)};out=[]
    for m in maps+[{v:k for k,v in m.items()} for m in maps]:
        out.append([inv[m[v]] if v in m and m[v] in inv else -1 for v in labels])
    return np.array(out,np.int64)
def seed_for(maps):
    choices=[]
    for mask in range(1,256):
        which=tuple(i for i in range(8) if mask>>i&1);domain=[j for j in range(maps.shape[1]) if all(maps[i,j]>=0 for i in which)]
        if len(domain)>=6:choices.append(((-len(which),-len(domain),which),domain))
    if choices:
        key,domain=min(choices);return domain[:6],dict(generators=list(key[2]),intersection_size=len(domain))
    return list(range(6)),dict(generators=[],intersection_size=0)
def coefficients():
    return [list(a) for a in itertools.product(range(3),repeat=6) if sum(a)%3==0 and any(a) and next(x for x in a if x)==1]
def analyze(maps,seed):
    out=[]
    for coeff in coefficients():
        row=np.zeros((1,maps.shape[1]),np.int64);row[0,seed]=coeff
        basis,hist,pair=closure(row,maps)
        out.append(dict(coefficients=coeff,rank=len(basis),basis=basis.tolist(),history=hist.tolist(),collision=list(pair)))
    assert len(out)==121
    return dict(seed=seed,cases=out,rejected=all(c['collision'][0]>=0 for c in out))
def affine_fixtures():
    out=[]
    for number in range(12):
        rng=random.Random(376001+number);labels=rng.sample(range(83),83);keys=[];maps=[];coordinates={labels[x]:[(x//3**j)%3 for j in range(4)] for x in range(81)}
        for size in [50,50,50,30]:
            a=np.eye(4,dtype=np.int64)
            for _ in range(16):
                i,j=rng.sample(range(4),2);a[i]=(a[i]+rng.choice([1,2])*a[j])%3
            b=[rng.randrange(3) for _ in range(4)];m={}
            domain=rng.sample(range(81),size)
            for x in domain:
                v=coordinates[labels[x]];w=[(sum(int(a[i,j])*v[j] for j in range(4))+b[i])%3 for i in range(4)];y=sum(c*3**j for j,c in enumerate(w));m[labels[x]]=labels[y]
            maps.append(m);keys.append(dict(A=a.tolist(),b=b,domain=domain))
        chosen=sorted(coordinates);arrays=array_maps(maps,chosen);seed,info=seed_for(arrays);result=analyze(arrays,seed)
        matching=[]
        for i,c in enumerate(result['cases']):
            if all(sum(c['coefficients'][j]*coordinates[chosen[seed[j]]][axis] for j in range(6))%3==0 for axis in range(4)):
                assert c['collision'][0]<0
                assert all(all(sum(row[j]*coordinates[chosen[j]][axis] for j in range(81))%3==0 for axis in range(4)) for row in c['basis'])
                matching.append(i)
        assert matching and not result['rejected'];out.append(dict(seed_rng=376001+number,labeling=labels,keys=keys,maps=[sorted(m.items()) for m in maps],labels=chosen,seed_info=info,result=result,valid_known_cases=matching))
        print('fixture',number,'survivors',sum(c['collision'][0]<0 for c in result['cases']),flush=True)
    return out
def main():
    rng=random.Random(376000);tiny=[]
    for _ in range(32):
        n=rng.randrange(2,6);m=rng.randrange(1,5);source=np.array([[rng.randrange(3) for j in range(n)] for i in range(m)],np.int64);basis=rref(source);domain=np.array([bool(rng.randrange(2)) for j in range(n)])
        allrows={tuple(sum(coeff[i]*int(source[i,j]) for i in range(m))%3 for j in range(n)) for coeff in itertools.product(range(3),repeat=m)}
        got=intersection(basis,domain);want={v for v in allrows if all(not v[j] for j in range(n) if not domain[j])};actual={tuple(sum(coeff[i]*int(got[i,j]) for i in range(len(got)))%3 for j in range(n)) for coeff in itertools.product(range(3),repeat=len(got))};assert actual==want
        tiny.append(dict(source=source.tolist(),domain=domain.tolist(),basis=basis.tolist(),intersection=got.tolist()))
    fixtures=affine_fixtures()
    negmaps=[dict((i,(i+1)%7) for i in range(7)),dict((i,1 if i==0 else 0 if i==1 else i) for i in range(7)),dict((i,i) for i in range(7)),dict((i,i) for i in range(7))]
    negative_arrays=array_maps(negmaps,list(range(7)));negseed,neginfo=seed_for(negative_arrays);negative=analyze(negative_arrays,negseed);assert negative['rejected']
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());rows={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,rows.values()))==1036
    maps=extract(rows);parts=components(maps[:3]);labels=parts[0];assert len(labels)==68
    arrays=array_maps(maps,labels);seed,info=seed_for(arrays);actual=analyze(arrays,seed)
    controls=[]
    for index in range(16):
        rr=random.Random(376201+index);p=rr.sample(range(83),83);renamed={n:[p[v] for v in row] for n,row in rows.items()};rmaps=extract(renamed)
        transported=array_maps(rmaps,[p[v] for v in labels]);assert np.array_equal(arrays,transported)
        controls.append(dict(seed_rng=376201+index,rename=p,transported_labels=[p[v] for v in labels],arrays_identical=True))
    deps=[H/'PLAN.md',H/'run.py',H/'algebra.py',ROOT/'data/corpus.json',ROOT/'experiments/affine81_word_cycles/PLAN.md']
    result=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in deps},tiny=tiny,fixtures=fixtures,negative=dict(maps=[sorted(m.items()) for m in negmaps],seed_info=neginfo,result=negative),actual=dict(maps=[sorted(m.items()) for m in maps],labels=labels,components=parts,seed_info=info,result=actual),controls=controls,control_note='All16 transported arrays identical; closure reused, not17 independent analyses',terminal=True)
    (H/'result.json').write_bytes(canonical(result)+b'\n');print('ACTUAL',actual['rejected'],'survivors',sum(c['collision'][0]<0 for c in actual['cases']),'ranks',dict((r,sum(c['rank']==r for c in actual['cases'])) for r in sorted({c['rank'] for c in actual['cases']})),flush=True)

if __name__=='__main__':main()
