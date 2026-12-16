import os
for _v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import concurrent.futures as cf
import itertools
import json
import random
import time
from hashlib import sha256
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PAIRS=list(itertools.combinations(range(13),2))
WINDOWS=[('E2',40,71,'E2',75,106),('E4',58,90,'E5',59,91),
         ('E4',69,102,'W4',72,105),('E1',34,50,'W1',34,50)]

def save(name,x):
    (HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def component(maps):
    adj={i:set() for i in range(83)}
    for m in maps:
        for a,b in m.items():
            adj[a].add(b);adj[b].add(a)
    todo=set(adj);groups=[]
    while todo:
        g={min(todo)};stack=list(g)
        while stack:
            for b in adj[stack.pop()]-g:g.add(b);stack.append(b)
        todo-=g;groups.append(sorted(g))
    return max(groups,key=len)

def classes(maps,labels):
    n=len(labels);idx={a:i for i,a in enumerate(labels)}
    pairs=list(itertools.combinations(range(n),2));index={p:i for i,p in enumerate(pairs)}
    parent=list(range(len(pairs)))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for m in maps:
        edges=[(idx[a],idx[b]) for a,b in m.items() if a in idx]
        for (a,b),(c,d) in itertools.combinations(edges,2):
            x,y=root(index[tuple(sorted((a,c)))]),root(index[tuple(sorted((b,d)))])
            parent[y]=x
    roots=sorted({root(i) for i in range(len(pairs))});ridx={a:i for i,a in enumerate(roots)}
    cls=np.array([ridx[root(i)] for i in range(len(pairs))])
    return np.array(pairs).T,cls,np.bincount(cls)

def project_a(x,ij,cls,counts):
    v=(np.bincount(cls,weights=x[ij[0],ij[1]])/counts>=0.5).astype(float)
    out=np.eye(len(x))*2;out[ij[0],ij[1]]=v[cls];out[ij[1],ij[0]]=v[cls]
    return out

def project_b(x):
    val,vec=np.linalg.eigh((x+x.T)/2)
    keep=np.maximum(val[-13:],0)
    return (vec[:,-13:]*keep)@vec[:,-13:].T

def reconstruct(g,labels,maps):
    # In K13 missing <=11 edges, at most one vertex has degree<=3.
    # Every degree>=4 star is a maximal clique of size>=4 in the line graph.
    assert len(labels)>=67
    neighbors=[set(np.flatnonzero(g[i]==1).tolist()) for i in range(len(labels))]
    stars=set()
    for a in range(len(labels)):
        for b in neighbors[a]:
            if b<=a:continue
            common=neighbors[a]&neighbors[b]
            core={c for c in common if neighbors[c]&common}
            if len(core)<2:continue
            if not all(y in neighbors[x] for x,y in itertools.combinations(core,2)):return None
            stars.add(frozenset(core|{a,b}))
    stars=sorted(stars,key=lambda s:tuple(sorted(s)))
    if len(stars) not in (12,13):return None
    incidences=[[j for j,s in enumerate(stars) if a in s] for a in range(len(labels))]
    if any(len(s) not in (1,2) for s in incidences):return None
    incomplete=[a for a,s in enumerate(incidences) if len(s)==1]
    if incomplete:
        if len(stars)!=12 or len(incomplete)>3:return None
        for a in incomplete:incidences[a].append(12)
    elif len(stars)!=13:return None
    if len({tuple(e) for e in incidences})!=len(labels):return None
    rebuilt=np.array([[len(set(a)&set(b)) for b in incidences] for a in incidences])
    if not np.array_equal(g,rebuilt):return None
    chart=dict(zip(labels,incidences));perms=[]
    for m in maps:
        dom=[set(range(13)) for _ in range(13)]
        for a,b in m.items():
            if a not in chart:continue
            for v in chart[a]:dom[v]&=set(chart[b])
        owner={}
        def augment(v,seen):
            for w in sorted(dom[v]-seen):
                seen.add(w)
                if w not in owner or augment(owner[w],seen):owner[w]=v;return True
            return False
        if not all(augment(v,set()) for v in sorted(range(13),key=lambda v:len(dom[v]))):return None
        p=[-1]*13
        for w,v in owner.items():p[v]=w
        if not all(sorted(p[v] for v in chart[a])==chart[b] for a,b in m.items() if a in chart):return None
        perms.append(p)
    return dict(chart={str(a):e for a,e in chart.items()},permutations=perms)

def worker(args):
    maps,labels,seed,deadline,folder=args
    ij,cls,counts=classes(maps,labels);rng=np.random.default_rng(seed);n=len(labels)
    x=rng.normal(22/77,0.3,(n,n));x=(x+x.T)/2;np.fill_diagonal(x,2)
    best=float('inf');history=[];iterations=0;witness=None;start=time.monotonic()
    while time.monotonic()<deadline:
        a=project_a(x,ij,cls,counts)
        x+=project_b(2*a-x)-a
        iterations+=1
        if iterations%100==0:
            eig=np.linalg.eigvalsh(a)
            defect=float(np.dot(eig[:-13],eig[:-13])+np.dot(np.minimum(eig[-13:],0),np.minimum(eig[-13:],0)))
            if defect<best:
                best=defect;history.append([iterations,round(time.monotonic()-start,3),best])
            if defect<1e-8:
                witness=reconstruct(a,labels,maps)
                if witness:break
    out=dict(seed=seed,iterations=iterations,seconds=time.monotonic()-start,
             best_squared_rank_psd_defect=best,history=history,witness=witness)
    (HERE/folder/f'{seed}.json').write_text(json.dumps(out,indent=2)+'\n')
    return out

def fit(name,maps,budget=180):
    labels=component(maps)
    if len(labels)<67:return dict(status='STRUCTURAL_GATE_FAILED',labels=labels)
    folder=HERE/name;folder.mkdir(exist_ok=True)
    start=time.monotonic();deadline=start+budget
    with cf.ProcessPoolExecutor(max_workers=16) as pool:
        futures=[pool.submit(worker,(maps,labels,747000+j,deadline,name)) for j in range(16)]
        results=[f.result() for f in futures]
    witnesses=[r['witness'] for r in results if r['witness']]
    out=dict(status='COMPATIBLE_MAIN_GEOMETRY' if witnesses else 'UNKNOWN',
             labels=labels,domains=[sum(a in labels for a in m) for m in maps],
             seconds=time.monotonic()-start,results=results)
    save(name+'.json',out)
    print(json.dumps(dict(phase=name,status=out['status'],seconds=out['seconds'],
                         best=min(r['best_squared_rank_psd_defect'] for r in results))),flush=True)
    return out

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    actual=[dict(zip(rows[a][s:e],rows[b][t:f],strict=True)) for a,s,e,b,t,f in WINDOWS]
    sourcepath=ROOT/'experiments/pair_linear_graph/source.json'
    source=json.loads(sourcepath.read_bytes());maps=[{int(k):v for k,v in m.items()} for m in source['direct']]
    labels=component(maps);truth={a:PAIRS[source['positions'][a]] for a in labels}
    g=np.array([[len(set(truth[a])&set(truth[b])) for b in labels] for a in labels],float)
    ij,cls,counts=classes(maps,labels)
    assert np.array_equal(g,project_a(g,ij,cls,counts))
    assert np.max(np.abs(g-project_b(g)))<1e-10
    assert reconstruct(g,labels,maps)
    # Fresh complete and partial root extraction, including one degree1/2/3 star.
    rng=random.Random(747999);checks=0
    for missing in range(12):
        for mode in ('random','star'):
            removed=set(rng.sample(PAIRS,missing) if mode=='random' else [(0,i) for i in range(1,missing+1)])
            edges=[p for p in PAIRS if p not in removed];rng.shuffle(edges)
            gram=np.array([[len(set(a)&set(b)) for b in edges] for a in edges],float)
            assert reconstruct(gram,list(range(len(edges))),[{} for _ in range(4)])
            checks+=1
    save('preflight.json',dict(status='PASS',known_source_geometry=True,
                              fresh_partial_root_checks=checks,numpy=np.__version__,
                              source_sha256=digest(sourcepath)))
    print('Preflight PASS; source truth satisfies both projections and exact root/action replay',flush=True)
    paired=fit('paired_source',maps)
    # No actual or fresh fit after a failed paired recovery gate.
    out=dict(paired_gate=paired['status']=='COMPATIBLE_MAIN_GEOMETRY',
             actual_admitted=False,full_physical_keys=0,
             windows=WINDOWS,coordinates='zero-based/header-inclusive/half-open',
             hashes={str(p.relative_to(ROOT)):digest(p) for p in
                     [ROOT/'data/corpus.json',sourcepath,HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'paired_source.json']})
    if out['paired_gate']:
        # Stop for the preregistered fresh-source construction before exposing
        # any actual fit. A follow-up driver must retain these frozen budgets.
        out['next']='fresh geometric plant747100; actual still unrun'
    save('result.json',out)

if __name__=='__main__':main()
