import collections,itertools,json,math,time,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
IDENT=tuple(range(9));TRIPLES=list(itertools.combinations(range(9),3))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compose(a,b):return tuple(a[b[i]]for i in range(9))
def cycle_type(p):
    seen=set();parts=[]
    for x in range(9):
        if x in seen:continue
        k=0
        while x not in seen:seen.add(x);k+=1;x=p[x]
        parts.append(k)
    return sorted(parts)
def partitions(n,least=1):
    if n==0:yield []
    for i in range(least,n+1):
        for p in partitions(n-i,i):yield [i]+p
def fixed_triples(parts):return math.comb(parts.count(1),3)+parts.count(1)*parts.count(2)+parts.count(3)
def triple_orbits(gens):
    unseen=set(TRIPLES);sizes=[]
    while unseen:
        root=min(unseen);seen={root};todo=[root]
        for t in todo:
            for p in gens:
                u=tuple(sorted(p[x]for x in t))
                if u not in seen:seen.add(u);todo.append(u)
        unseen-=seen;sizes.append(len(seen))
    return sorted(sizes)
def perm(*cycles):
    p=list(IDENT)
    for cyc in cycles:
        for x,y in zip(cyc,cyc[1:]+cyc[:1]):p[x]=y
    return tuple(p)
def mul(a,b):
    out=0
    while b:
        if b&1:out^=a
        b>>=1;a<<=1
        if a&8:a^=11
    return out
def projective():
    inv={a:next(b for b in range(1,8)if mul(a,b)==1)for a in range(1,8)};matrices=set()
    for m in itertools.product(range(8),repeat=4):
        a,b,c,d=m
        if mul(a,d)==mul(b,c):continue
        k=inv[next(v for v in m if v)];matrices.add(tuple(mul(v,k)for v in m))
    actions=[]
    for a,b,c,d in sorted(matrices):
        p=[]
        for x in range(8):
            num=mul(a,x)^b;den=mul(c,x)^d;p.append(8 if den==0 else mul(num,inv[den]))
        p.append(8 if c==0 else mul(a,inv[c]));actions.append(tuple(p))
    assert len(actions)==len(set(actions))==504
    sigma=tuple([mul(x,x)for x in range(8)]+[8]);frobs=[IDENT,sigma,compose(sigma,sigma)]
    extended=sorted({compose(p,f)for p in actions for f in frobs});assert len(extended)==1512
    translation=tuple([x^1 for x in range(8)]+[8]);scaling=tuple([mul(2,x)for x in range(8)]+[8]);inversion=tuple([8]+[inv[x]for x in range(1,8)]+[0])
    gens=[translation,scaling,inversion]
    for group,gs in [(set(actions),gens),(set(extended),gens+[sigma])]:
        seen={IDENT};todo=[IDENT]
        for p in todo:
            for g in gs:
                q=compose(g,p)
                if q not in seen:seen.add(q);todo.append(q)
        assert seen==group
    return actions,extended,gens,sigma
def transport(rows,external,trim):
    paths={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;steps={}
        for i,c in enumerate(row):
            if external and i==0:continue
            target=loc[c];steps[i]=(blank,target);loc[c],blank=blank,target
        paths[n]=steps
    maps=[]
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29+trim,57,'E2',34+trim),('E1',34,50,'W1',34)]:
        m={}
        for i in range(s,e):
            for x,y in zip(paths[a][i],paths[b][t+i-s]):assert m.get(x,y)==y;m[x]=y
        maps.append(m)
    return maps
def component_sizes(maps):
    adj=collections.defaultdict(set)
    for m in maps:
        for x,y in m.items():adj[x].add(y);adj[y].add(x)
    unseen=set(range(84));sizes=[]
    while unseen:
        root=min(unseen);seen={root};todo=[root]
        for x in todo:
            for y in adj[x]-seen:seen.add(y);todo.append(y)
        unseen-=seen;sizes.append(len(seen))
    return sorted(sizes,reverse=True)
def main():
    begin=time.monotonic();cat=json.loads((HERE/'catalogue.json').read_bytes());assert cat['degree']==9 and cat['count']==34
    assert [r['id']for r in cat['groups']]==[[9,i]for i in range(1,35)]
    parts=list(partitions(9));assert len(parts)==30
    inventory=[dict(parts=p,order=math.lcm(*p),fixed_triples=fixed_triples(p))for p in parts]
    allowed=[r['parts']for r in inventory if r['order']>2 and r['fixed_triples']>=10]
    assert allowed==[[1,1,1,1,1,1,3],[1,1,1,1,1,4]]
    pgl,semi,pgens,sigma=projective();controls=[dict(name='cut_turn_A9',generators=[perm(tuple(range(9))),perm((0,1,2))],order=181440),
        dict(name='cut_swap_S9',generators=[perm(tuple(range(9))),perm((0,1))],order=362880),
        dict(name='point_stabilizer_S8',generators=[perm(tuple(range(8))),perm((0,1))],order=40320),
        dict(name='three_block_wreath',generators=[perm((0,1)),perm((0,1,2)),perm((0,3,6),(1,4,7),(2,5,8)),perm((0,3),(1,4),(2,5))],order=1296),
        dict(name='PGL2_F8',generators=pgens,order=504),dict(name='semilinear_PGL2_F8',generators=pgens+[sigma],order=1512)]
    for c in controls:c['triple_orbits']=triple_orbits(c['generators'])
    projective_stats=[dict(order=len(group),noninvolutive_max_fixed_triples=max(fixed_triples(cycle_type(p))for p in group if math.lcm(*cycle_type(p))>2))for group in [pgl,semi]]
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036;cases={}
    for external in [False,True]:
        for trim in [0,1]:
            name=f'raw{int(external)}_h5trim{trim}';maps=transport(rows,external,trim);S=maps[-1]
            fixed=[x for x,y in S.items()if x==y];path=next([x,y,S[y]]for x,y in S.items()if y in S and len({x,y,S[y]})==3)
            assert len(fixed)==10
            cases[name]=dict(maps=maps,main_component=max(component_sizes(maps[:3])),all_component=max(component_sizes(maps)),stutter_fixed=fixed,stutter_path=path)
    bounds=[dict(card_split=a,maximum=max(math.comb(a,k)*math.comb(9-a,3-k)for k in range(4)if k<=a and 3-k<=9-a))for a in range(1,9)]
    assert max(c['maximum']for c in bounds)==56 and controls[3]['triple_orbits']==[3,27,54]
    eligible=[r for r in cat['groups']if max(r['triple_orbits'])>56 and (r['has3']or r['has4'])]
    assert sorted(r['order']for r in eligible)==[181440,362880]
    inp=dict(cases=cases,cycle_inventory=inventory,stutter_types=allowed,intransitive_bounds=bounds,controls=controls,projective_stats=projective_stats)
    (HERE/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'export.g',HERE/'catalogue.json',HERE/'run.py',HERE/'inputs.json']
    rec=dict(eligible=eligible,projective_stats=projective_stats,seconds=time.monotonic()-begin,
        hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(rec,indent=2)+'\n')
    print(json.dumps(dict(groups=34,primitive=sum(r['primitive']for r in cat['groups']),eligible=[dict(id=r['id'],order=r['order'])for r in eligible],
        projective=projective_stats,components={n:[c['main_component'],c['all_component']]for n,c in cases.items()},seconds=rec['seconds']),indent=2))
if __name__=='__main__':main()
