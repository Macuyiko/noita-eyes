from pathlib import Path
import json,itertools,subprocess,random,collections
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CHART=ROOT/'experiments/three_slot_chart_join/full_panel.json'
CORPUS=ROOT/'data/corpus.json'

def blocks(z):
    triples=[{2*u+1,2*u+2,s} for u,s in enumerate(z)]
    out=[(0,(u,),t) for u,t in enumerate(triples)]
    for a,b in itertools.combinations(range(len(z)),2):
        both=triples[a]&triples[b]
        if not both:continue
        if z[a] in triples[b]-{z[b]}:a,b=b,a
        mode=1 if z[a]==z[b] else 2 if z[b]==2*a+1 else 3
        assert mode<3 or z[b]==2*a+2
        out.append((mode,(a,b),triples[a]|triples[b]))
    return out

def model_solver(tag,m,seconds):
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=seconds
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (HERE/(tag+'.log')).open('w') as f:
        solver.log_callback=f.write;status=solver.solve(m)
    return solver,status

def capacity(bs):
    m=cp_model.CpModel();vs=[m.new_bool_var('') for b in bs]
    for q in range(83):m.add(sum(v for v,b in zip(vs,bs) if q in b[2])<=1)
    m.maximize(sum(v*len(b[2]) for v,b in zip(vs,bs)))
    s,status=model_solver('capacity',m,20)
    assert status==cp_model.OPTIMAL
    return [b for v,b in zip(vs,bs) if s.value(v)]

def physical(chart,word,deck):
    d=deck.copy();out=[]
    for u in word:
        h=2*u+1;t=h+1;s=chart[u]
        out.append(d[h]);d[h],d[t],d[s]=d[s],d[h],d[t]
    return out

def one(cols,actors,z):
    m={};inv={};w=[];d=list(range(83))
    def go(i):
        if i==len(cols):return True
        c=cols[i]
        for u in actors:
            h=2*u+1;t=h+1;s=z[u];v=d[h]
            if m.get(v,c)!=c or inv.get(c,v)!=v:continue
            fresh=v not in m;m[v]=c;inv[c]=v
            d[h],d[t],d[s]=d[s],d[h],d[t];w.append(u)
            if go(i+1):return True
            w.pop();d[h],d[t],d[s]=d[t],d[s],d[h]
            if fresh:del m[v];del inv[c]
        return False
    assert go(0)
    return w,m

def fit(tag,x,z,bs,cap):
    cmd=['docker','run','--rm','-i','--entrypoint','/case/sets','-v',str(HERE)+':/case','eyes-kissat-proof-n859']
    inp=' '.join(map(str,[len(x),5,*x]))
    native=subprocess.run(cmd,input=inp,text=True,capture_output=True,check=True)
    by_type=[[] for _ in range(4)];counts=[0]*4
    rng=random.Random(1002)
    # Stratified reservoir by the rarest candidate-bearing label. Exact native set catalogue, capped SAT.
    for line in native.stdout.splitlines():
        mask,*cs=map(int,line.split());cs=tuple(cs)
        for mode in range(4):
            if mask>>mode&1:by_type[mode].append(cs)
    m=cp_model.CpModel();vars_by_label=collections.defaultdict(list)
    ntype=[];fitted=[]
    for mode,options in enumerate(by_type):
        counts[mode]=len(options)
        freq=collections.Counter(c for o in options for c in o)
        bins=collections.defaultdict(list)
        for opt in options:bins[min(opt,key=lambda c:(freq[c],c))].append(opt)
        sel=[o for bucket in bins.values() for o in rng.sample(bucket,min(len(bucket),cap))]
        vs=[m.new_bool_var('') for o in sel]
        for v,cs in zip(vs,sel):
            for c in cs:vars_by_label[c].append(v)
        ntype.append(sum(vs));fitted.extend(zip(vs,itertools.repeat(mode),sel))
    physical_vars=[m.new_bool_var('') for b in bs]
    for i,term in enumerate(ntype):m.add(term==sum(v for v,b in zip(physical_vars,bs) if b[0]==i))
    for q in range(83):m.add(sum(v for v,b in zip(physical_vars,bs) if q in b[2])<=1)
    for c in set(x):m.add(sum(vars_by_label[c])==1)
    s,status=model_solver(tag,m,35)
    result=dict(status=s.status_name(status),catalogue=counts,selected=len(fitted),length=len(x))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        active=collections.defaultdict(list)
        for v,b in zip(physical_vars,bs):
            if s.value(v):active[b[0]].append(b[1])
        word=[None]*len(x);labels={}
        for v,mode,cs in fitted:
            if not s.value(v):continue
            locations=[i for i,c in enumerate(x) if c in cs]
            w,mapping=one([x[i] for i in locations],active[mode].pop(),z)
            for i,u in zip(locations,w):word[i]=u
            assert labels.keys().isdisjoint(mapping);labels.update(mapping)
        assert len(labels)==len(set(x))
        labels.update(zip(sorted(set(range(83))-labels.keys()),sorted(set(range(83))-set(x)),strict=True))
        d=[labels[i] for i in range(83)]
        assert physical(z,word,d)==x
        result.update(word=word,deck=d)
    (HERE/(tag+'.json')).write_text(json.dumps(result,indent=2));print(tag,status,counts,len(fitted),flush=True)
    return result
if __name__=='__main__':
    rows=json.loads(CORPUS.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    z=json.loads(CHART.read_bytes())['recipe'];bs=blocks(z);chosen=capacity(bs)
    rng=random.Random(1002);us=[u for _,actors,_ in chosen for u in actors]
    w=rng.choices(us,k=len(rows['E1']));deck=rng.sample(range(83),83)
    plant=physical(z,w,deck)
    (HERE/'source.json').write_text(json.dumps(dict(word=w,deck=deck,ct=plant)))
    print('capacity',sum(len(b[2]) for b in chosen),'plant alphabet',len(set(plant)),flush=True)
    for name,ct in [('plant',plant)]+[(p,rows[p]) for p in ['E1','W1','W2']]:
        fit(name,ct,z,bs,250)
