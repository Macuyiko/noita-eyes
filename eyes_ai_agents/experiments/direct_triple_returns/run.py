"""Key-free necessary screen; not a cipher key recovery experiment."""
import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[('H1','E2',40,71,'E2',75),('H3','E4',69,102,'W4',72),('H5','W1',30,57,'E2',35),('S','E1',34,50,'W1',34)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def automaton(n=9,k=3):
    states=list(itertools.combinations(range(n),k));collector=states[0];edges={}
    for mark in states:
        dest=set()
        for head in states[1:]:
            if head==mark:continue
            order=head+tuple(x for x in range(n)if x not in head)
            dest.add(tuple(i for i,x in enumerate(order)if x in mark))
        edges[mark]=dest
    reachable=[{collector}]
    while True:
        nextset=set().union(*(edges[s]for s in reachable[-1]))
        if nextset==reachable[-1]:break
        assert nextset not in reachable,'unexpected periodic reachability'
        reachable.append(nextset)
    return states,edges,reachable
def domains(rows,reachable):
    unrestricted=set(itertools.combinations(range(9),3))-{(0,1,2)};out={};records=[]
    for name,row in rows.items():
        last={}
        for i,c in enumerate(row):
            domain=unrestricted.copy()
            if c in last:
                gap=i-last[c];domain&=reachable[min(gap-1,len(reachable)-1)]
                records.append(dict(panel=name,previous=last[c],current=i,label=c,gap=gap,domain=sorted(domain)))
            out[name,i]=domain;last[c]=i
    return out,records
def screen(rows,external,reachable):
    dom,records=domains(rows,reachable);parent={cell:cell for cell in dom}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):parent[find(a)]=find(b)
    prefixes={}
    for name,row in rows.items():
        for i in range(len(row)):
            prefix=tuple(row[:i+1]);cell=name,i
            if prefix in prefixes:union(cell,prefixes[prefix])
            else:prefixes[prefix]=cell
    ties=[]
    for label,a,start,end,b,target in WINDOWS:
        for offset in range(end-start):
            x=(a,start+offset-int(external));y=(b,target+offset-int(external));assert x in dom and y in dom
            union(x,y);ties.append([label,list(x),list(y)])
    groups={}
    for cell in dom:groups.setdefault(find(cell),[]).append(cell)
    classes=[]
    for cells in groups.values():
        allowed=set.intersection(*(dom[cell]for cell in cells))
        if len(cells)>1 or len(allowed)<83:
            classes.append(dict(cells=[list(c)for c in cells],domain=sorted(allowed)))
    return dict(cells=len(dom),classes=len(groups),ties=ties,returns=records,
        restricted_cells=sum(len(d)<83 for d in dom.values()),
        empty_cells=[list(c)for c,d in dom.items()if not d],
        empty_classes=[r for r in classes if not r['domain']],details=classes,
        equalities_sharpened_cells=sum(len(set.intersection(*(dom[c]for c in cells)))<len(dom[cell])for cells in groups.values()for cell in cells))
def main():
    start=time.monotonic();states,edges,reachable=automaton()
    full=json.loads((ROOT/'data/corpus.json').read_text())['full']
    sources=json.loads((ROOT/'experiments/direct_triple_word_ties/sources.json').read_text())
    if isinstance(sources,dict):sources=sources['sources']
    actual={str(e):screen({n:r[e:]for n,r in full.items()},e,reachable)for e in [0,1]}
    controls=[]
    for src in sources:
        result=screen(src['rows'],src['external'],reachable)
        dom,_=domains(src['rows'],reachable)
        assert all(tuple(states[1:][h])in dom[n,i]for n,w in src['inputs'].items()for i,h in enumerate(w))
        for group in result['details']:
            values={src['inputs'][n][i]for n,i in group['cells']};assert len(values)==1
            assert states[1:][next(iter(values))]in map(tuple,group['domain'])
        controls.append(dict(seed=src['seed'],key_sha256=src['key_sha256'],screen=result))
    negative=domains({'negative':[0,0]},reachable)[0];assert not negative['negative',1]
    common=set.intersection(*reachable[1:]);disjoint=[(i+1,j+1)for i,a in enumerate(reachable)for j,b in enumerate(reachable)if i and j and not a&b]
    result=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),coordinates='zero-based, header-inclusive, half-open; return records use encrypted payload indices; add external to recover raw',
        states=states,transitions={str(states.index(s)):sorted(states.index(t)for t in edges[s])for s in states},
        reachable=[sorted(r)for r in reachable],fixed_point_gap=len(reachable),common_legal_return_heads=sorted(common),disjoint_legal_return_domain_pairs=disjoint,
        adjacent_double_negative=True,actual=actual,controls=controls,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'data/corpus.json',ROOT/'experiments/direct_triple_word_ties/sources.json',HERE/'PLAN.md',HERE/'run.py']},elapsed_seconds=time.monotonic()-start)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(reachable_sizes=list(map(len,reachable)),common_heads=sorted(common),actual={e:{k:v for k,v in r.items()if k not in ['details','returns','ties']}for e,r in actual.items()},elapsed=result['elapsed_seconds'])))
if __name__=='__main__':main()
