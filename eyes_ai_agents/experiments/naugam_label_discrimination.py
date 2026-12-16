"""Evaluate cross-panel label information in the frozen N1906 scan."""
import hashlib
import itertools
import json
import random
import subprocess
import tempfile
from collections import Counter,defaultdict
from pathlib import Path
from naugam_root_neighbors import ROOT,control,sha

def aligned(rows):
    return [tuple(i for i,(x,y) in enumerate(zip(a,b)) if x==y)
            for a,b in itertools.combinations(rows,2)]

def replace_labels(original,seed):
    rng=random.Random(seed)
    rows=[r.copy() for r in original]
    pinned=[{r[0],11} for r in rows]
    for i,j in itertools.combinations(range(len(rows)),2):
        for x,y in zip(rows[i],rows[j]):
            if x==y:pinned[i].add(x);pinned[j].add(y)
    buckets=[];locations=[]
    for i,row in enumerate(rows):
        loc=defaultdict(list)
        for t,c in enumerate(row):loc[c].append(t)
        locations.append(loc);freq=defaultdict(list)
        for c,ts in loc.items():
            if c not in pinned[i]:freq[len(ts)].append(c)
        buckets.extend((i,group) for group in freq.values() if len(group)>=2)
    accepted=0
    for _ in range(5000):
        i,group=rng.choice(buckets);a,b=rng.sample(group,2)
        u=locations[i][a];v=locations[i][b]
        if any(t<len(row) and row[t]==c for j,row in enumerate(rows) if j!=i for c,ts in ((b,u),(a,v)) for t in ts):continue
        for t in u:rows[i][t]=b
        for t in v:rows[i][t]=a
        locations[i][a],locations[i][b]=v,u
        accepted+=1
    assert aligned(original)==aligned(rows)
    for r,s in zip(original,rows):
        assert Counter(r)==Counter(s)
        assert len(set(zip(r,s)))==len(set(r))==len(set(s))
    distance=sum(a!=b for r,s in zip(original,rows) for a,b in zip(r,s))
    return rows,dict(accepted=accepted,changed_cells=distance,sha256=hashlib.sha256(json.dumps(rows).encode()).hexdigest())

def summarize(grids):
    src=grids[0];others=grids[1:]
    def survivors(g):return {p for p,v in g.items() if v=='survives'}
    real=survivors(src);controls=[survivors(g) for g in others]
    support=Counter(p for s in controls for p in s)
    uniqueness=[len(s-set.union(*(others_ for j,others_ in enumerate(controls) if j!=i))) for i,s in enumerate(controls)]
    return dict(observed=len(real),controls=list(map(len,controls)),only_observed=sorted(real-set.union(*controls)),
                observed_in_every_control=len(real.intersection(*controls)),survival_histogram=dict(sorted(Counter(support[p] for p in real).items())),
                control_only_counts=uniqueness,union=len(set.union(real,*controls)),shared=len(set.intersection(real,*controls)))

if __name__=='__main__':
    source=ROOT/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    cs=Path(__file__).with_name('NaugamRootNeighbors.cs')
    sets={};generation={};plant_keys={}
    for name in ['target','2/39','30/11']:
        if name=='target':base=rows
        else:
            d,s=map(int,name.split('/'));base,root=control(rows,d,s,41 if d==2 else 37)
            plant_keys[name]=hashlib.sha256(bytes(root)).hexdigest()
        sets[name]=base
        generation[name]=[]
        for i in range(24):
            sets[f'{name}-{i}'],meta=replace_labels(base,190700+i)
            generation[name].append(meta)
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work);(tmp/'Program.cs').write_bytes(cs.read_bytes())
        (tmp/'scan.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net9.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings></PropertyGroup></Project>')
        (tmp/'in.json').write_text(json.dumps(sets))
        subprocess.run(['dotnet','run','--configuration','Release','--project',str(tmp/'scan.csproj'),'--',str(tmp/'in.json'),str(tmp/'out.json')],check=True,stdout=subprocess.DEVNULL)
        grids=json.loads((tmp/'out.json').read_bytes())
    prior=Path(__file__).with_name('naugam_root_neighbors.json')
    old=json.loads(prior.read_bytes())['results'];summary={}
    for name in generation:
        assert old[name]==grids[name]
        gs=[grids[name]]+[grids[f'{name}-{i}'] for i in range(24)]
        summary[name]=summarize(gs)
        if name!='target':summary[name]['true_rule_survived_controls']=sum(g[name]=='survives' for g in gs[1:])
        v=summary[name];print(name,v['observed'],min(v['controls']),max(v['controls']),len(v['only_observed']),v['observed_in_every_control'],v.get('true_rule_survived_controls'),flush=True)
    file=Path(__file__)
    file.with_suffix('.json').write_text(json.dumps(dict(summary=summary,generation=generation,plant_keys=plant_keys,frame='raw0 common deck, no PT ties, all 5412 signed offsets; retrospective',hashes={p.name:sha(p) for p in (file,cs,source,prior,Path(__file__).with_name('naugam_root_neighbors.py'))})))
