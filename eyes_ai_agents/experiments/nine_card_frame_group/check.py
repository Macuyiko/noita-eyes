"""Independent Schreier-chain, cycle-membership and block-system audit."""
import collections,hashlib,importlib.util,itertools,json,math,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];ID=tuple(range(9));TRIPLES=list(itertools.combinations(range(9),3))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def comp(a,b):return tuple(a[b[x]]for x in range(9))
def inverse(p):return tuple(p.index(x)for x in range(9))
def chain(gens):
    gs=set(map(tuple,gens))-{ID};levels=[];order=1
    for base in range(9):
        reps={base:ID};todo=[base]
        for x in todo:
            for g in gs:
                y=g[x]
                if y not in reps:reps[y]=comp(g,reps[x]);todo.append(y)
        inv={x:inverse(p)for x,p in reps.items()};order*=len(reps);levels.append(inv)
        new=set()
        for x,t in reps.items():
            for g in gs:
                h=comp(inv[g[x]],comp(g,t))
                if h!=ID:new.add(h)
        gs=new
    assert not gs
    def contains(p):
        p=tuple(p)
        for base,inv in enumerate(levels):
            if p[base]not in inv:return False
            p=comp(inv[p[base]],p)
        return p==ID
    return order,contains
def orbit_sizes(gens,objects):
    unseen=set(objects);sizes=[]
    while unseen:
        seen={min(unseen)};pending=set(seen)
        while pending:
            x=pending.pop()
            for g in gens:
                y=tuple(sorted(g[v]for v in x))
                if y not in seen:seen.add(y);pending.add(y)
        unseen-=seen;sizes.append(len(seen))
    return sorted(sizes)
def blocks(rem):
    if not rem:yield ();return
    x=min(rem)
    for pair in itertools.combinations(sorted(rem-{x}),2):
        b=tuple(sorted((x,)+pair))
        for rest in blocks(rem-set(b)):yield (b,)+rest
BLOCKS=list(blocks(set(range(9))));assert len(BLOCKS)==280
def primitive(gens):
    for bs in BLOCKS:
        system=set(bs)
        if all({tuple(sorted(g[x]for x in b))for b in bs}==system for g in gens):return False
    return True
def single_cycles(length):
    out=[]
    for support in itertools.combinations(range(9),length):
        for tail in itertools.permutations(support[1:]):
            cyc=(support[0],)+tail;p=list(ID)
            for x,y in zip(cyc,cyc[1:]+cyc[:1]):p[x]=y
            out.append(tuple(p))
    assert len(out)==len(set(out));return out
def count_vectors(size=9,k=1):
    if k==10:
        if size==0:yield []
        return
    for amount in range(size//k+1):
        for rest in count_vectors(size-k*amount,k+1):yield [amount]+rest
def poly_mul(a,b):
    p=0
    for i in range(3):
        for j in range(3):
            if (a>>i)&(b>>j)&1:p^=1<<(i+j)
    for degree in [4,3]:
        if p>>degree&1:p^=0b1011<<(degree-3)
    return p
def field_groups():
    for a,b,c in itertools.product(range(8),repeat=3):
        assert poly_mul(poly_mul(a,b),c)==poly_mul(a,poly_mul(b,c))and poly_mul(a,b^c)==poly_mul(a,b)^poly_mul(a,c)
    inv={a:next(b for b in range(1,8)if poly_mul(a,b)==1)for a in range(1,8)};actions=set()
    for a,b,c,d in itertools.product(range(8),repeat=4):
        if poly_mul(a,d)==poly_mul(b,c):continue
        p=[]
        for x in range(8):
            num=poly_mul(a,x)^b;den=poly_mul(c,x)^d;p.append(8 if not den else poly_mul(num,inv[den]))
        p.append(8 if c==0 else poly_mul(a,inv[c]));actions.add(tuple(p))
    sigma=tuple([poly_mul(x,x)for x in range(8)]+[8]);extended={comp(p,s)for p in actions for s in [ID,sigma,comp(sigma,sigma)]}
    assert len(actions)==504 and len(extended)==1512;return [actions,extended]
def closure(gens):
    seen={ID};todo=[ID]
    for p in todo:
        for g in gens:
            q=comp(g,p)
            if q not in seen:seen.add(q);todo.append(q)
    return seen
def component_size(maps):
    adj=collections.defaultdict(set)
    for m in maps:
        for x,y in m.items():adj[x].add(y);adj[y].add(x)
    unseen=set(range(84));largest=0
    while unseen:
        seen={min(unseen)};pending=set(seen)
        while pending:
            x=pending.pop();fresh=adj[x]-seen;seen|=fresh;pending|=fresh
        unseen-=seen;largest=max(largest,len(seen))
    return largest
def main():
    begin=time.monotonic();cat=json.loads((HERE/'catalogue.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes());rec=json.loads((HERE/'result.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    assert cat['degree']==9 and cat['count']==34 and [r['id']for r in cat['groups']]==[[9,i]for i in range(1,35)]
    c3,c4=single_cycles(3),single_cycles(4);assert len(c3)==168 and len(c4)==756
    classified=[]
    for g in cat['groups']:
        gens=g['generators'];assert all(sorted(p)==list(range(9))for p in gens)and orbit_sizes(gens,[(i,)for i in range(9)])==[9]
        order,member=chain(gens);assert order==g['order']and primitive(gens)==g['primitive']and orbit_sizes(gens,TRIPLES)==g['triple_orbits']
        n3=sum(member(p)for p in c3);n4=sum(member(p)for p in c4);assert bool(n3)==g['has3']and bool(n4)==g['has4']
        if max(g['triple_orbits'])>56 and (n3 or n4):
            assert n3==168 and order in [181440,362880];classified.append(g)
    assert classified==rec['eligible']and sorted(g['order']for g in classified)==[181440,362880]
    inv=[]
    for counts in count_vectors():
        parts=[i+1 for i,count in enumerate(counts)for _ in range(count)];p=list(ID);start=0
        for length in parts:
            for j in range(length):p[start+j]=start+(j+1)%length
            start+=length
        fixed=sum(tuple(sorted(p[x]for x in t))==t for t in TRIPLES)
        inv.append(dict(parts=parts,order=math.lcm(*parts),fixed_triples=fixed))
    assert len(inv)==30 and sorted(inv,key=lambda r:r['parts'])==sorted(inp['cycle_inventory'],key=lambda r:r['parts'])
    assert [r['parts']for r in sorted(inv,key=lambda r:r['parts'])if r['order']>2 and r['fixed_triples']>=10]==inp['stutter_types']
    for record in inp['intransitive_bounds']:
        a=record['card_split'];sizes=collections.Counter(len(set(t)&set(range(a)))for t in TRIPLES);assert max(sizes.values())==record['maximum']<=56
    controls=[]
    fields=field_groups()
    for index,g in enumerate(inp['controls']):
        order,member=chain(g['generators']);assert order==g['order']and orbit_sizes(g['generators'],TRIPLES)==g['triple_orbits']
        if index==0:assert order==181440 and all(member(p)for p in c3)and not any(member(p)for p in c4)
        if index==1:assert order==362880 and all(member(p)for p in c3+c4)
        if index==2:assert max(g['triple_orbits'])==56
        if index==3:assert order==1296 and g['triple_orbits']==[3,27,54]and not primitive(g['generators'])
        if index>=4:
            group=closure(g['generators']);assert group==fields[index-4]
            maximum=0
            for p in group:
                if comp(p,p)==ID:continue
                fixed=sum(tuple(sorted(p[x]for x in t))==t for t in TRIPLES);maximum=max(maximum,fixed)
            assert dict(order=len(group),noninvolutive_max_fixed_triples=maximum)==inp['projective_stats'][index-4]and maximum==3
        controls.append(dict(name=g['name'],order=order,generator_sha256=digest(g['generators'])))
    transportpath=ROOT/'experiments/moving_pair_dial_quotient/check.py';s=importlib.util.spec_from_file_location('transport',transportpath);tr=importlib.util.module_from_spec(s);s.loader.exec_module(tr)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    for external in [False,True]:
        for trim in [0,1]:
            name=f'raw{int(external)}_h5trim{trim}';r=inp['cases'][name];maps=tr.transport(rows,external,trim)
            assert maps==[{int(k):v for k,v in m.items()}for m in r['maps']]
            assert component_size(maps[:3])==r['main_component']>56 and component_size(maps)==r['all_component']>56
            S=maps[-1];assert sorted(x for x,y in S.items()if x==y)==sorted(r['stutter_fixed'])and len(r['stutter_fixed'])==10
            x,y,z=r['stutter_path'];assert len({x,y,z})==3 and S[x]==y and S[y]==z
    out=dict(passed=True,groups=34,primitive=sum(g['primitive']for g in cat['groups']),all_single_cycle_membership_tests=34*(168+756),
        eligible_ids=[g['id']for g in classified],frame_group_orders=[g['order']for g in classified],controls=controls,
        result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),independent_transport_sha256=sha(transportpath),
        trusted_classification=dict(gap=cat['gap'],transgrp=cat['transgrp'],degree=9,count=34),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
