import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Group:
    def __init__(self,rec):
        self.id=rec['id'][1];self.T=rec['table'];self.e=rec['identity'];self.n=len(self.T)
        self.inv=[next(j for j in range(self.n)if self.T[i][j]==self.e)for i in range(self.n)]
        self.orders=[]
        for g in range(self.n):
            x=self.e
            for k in range(1,self.n+1):
                x=self.T[x][g]
                if x==self.e:self.orders.append(k);break
            else:raise AssertionError('invalid finite table')
    def conjugate(self,g,r):return self.T[self.T[r][g]][self.inv[r]]
    def closure(self,gens):
        seen={self.e};todo=[self.e]
        for x in todo:
            for g in gens:
                y=self.T[x][g]
                if y not in seen:seen.add(y);todo.append(y)
        return seen
    def classes(self,elements):
        unseen=set(elements);out=[]
        while unseen:
            g=min(unseen);c=sorted({self.conjugate(g,r)for r in range(self.n)});out.append(c);unseen-=set(c)
        return out
    def subgroups3(self):
        groups={tuple(sorted((self.e,g,self.T[g][g])))for g in range(self.n)if self.orders[g]==3};unseen=set(groups);out=[]
        while unseen:
            H=min(unseen);c=sorted({tuple(sorted(self.conjugate(g,r)for g in H))for r in range(self.n)})
            out.append(dict(H=list(H),conjugates=[list(x)for x in c],normal=len(c)==1));unseen-=set(c)
        return out
    def cosets(self,H):
        unseen=set(range(self.n));points=[];index={}
        while unseen:
            g=min(unseen);c=sorted({self.T[g][h]for h in H});i=len(points);points.append(c)
            for x in c:index[x]=i
            unseen-=set(c)
        assert len(points)==24
        actions=[[index[self.T[g][c[0]]]for c in points]for g in range(self.n)]
        return points,actions
def build_case(g,Hrec,Aclasses):
    points,actions=g.cosets(Hrec['H']);Fallowed=sorted({x for H in Hrec['conjugates']for x in H if x!=g.e});choices=[]
    for cls in Aclasses:
        A=cls[0]
        for F in Fallowed:
            B=g.T[g.inv[A]][F]
            if g.orders[B]<4 or len(g.closure([A,B]))!=72:continue
            choices.append([A,B,F])
    return dict(group=g.id,H=Hrec['H'],subgroup_class=Hrec,points=points,actions=actions,candidates=choices)
def raw(rows,trim=0):
    maps=[]
    for a,s,e,b,t in [('E4',68,102,'W4',71),('W1',29,57,'E2',34)]:
        pairs=list(zip(rows[a][s+trim:e],rows[b][t+trim:t+e-s]));m=dict(pairs)
        assert all(m[x]==y for x,y in pairs)and len(m)==len(set(m.values()));maps.append(m)
    return maps
def component(maps):
    adj=collections.defaultdict(set)
    for m in maps:
        for x,y in m.items():adj[x].add(y);adj[y].add(x)
    seen={77};todo=[77]
    for x in todo:
        for y in sorted(adj[x]-seen):seen.add(y);todo.append(y)
    return sorted(seen)
def fit_case(maps,nodes,case):
    ops=[]
    for m in maps:ops.extend([m,{y:x for x,y in m.items()}])
    records=[];hits=[]
    for ci,(A,B,F)in enumerate(case['candidates']):
        aa,bb=case['actions'][A],case['actions'][B];perms=[aa,[aa.index(i)for i in range(24)],bb,[bb.index(i)for i in range(24)]]
        for root in range(24):
            q={77:root};used={root:77};todo=[77];failure=None
            for x in todo:
                for op,m in enumerate(ops):
                    if x not in m:continue
                    y=m[x];z=perms[op][q[x]]
                    if y in q:
                        if q[y]!=z:failure=dict(kind='edge',x=x,y=y,op=op,actual=q[y],required=z);break
                    elif z in used:failure=dict(kind='collision',x=x,y=y,op=op,other=used[z],point=z);break
                    else:q[y]=z;used[z]=y;todo.append(y)
                if failure:break
            rec=dict(candidate=ci,root=root,assigned=q,failure=failure);records.append(rec)
            if failure is None:assert set(q)==set(nodes);hits.append(rec)
    return dict(group=case['group'],H=case['H'],records=records,hits=hits)
def fixture(g,case,nodes,seed):
    rng=random.Random(seed);labels=nodes+[next(x for x in range(83)if x not in nodes)];chart=dict(zip(labels,rng.sample(range(24),24)))
    inverse={v:k for k,v in chart.items()};r=rng.randrange(72);A,B,F=case['candidates'][0];gens=[g.conjugate(x,r)for x in (A,B)]
    maps=[{x:inverse[case['actions'][p][v]]for x,v in chart.items()}for p in gens]
    assert len(component(maps))==24
    return dict(group=g.id,seed=seed,chart=chart,generators=gens,maps=maps)
def known_isomorphism(groups,cases):
    path=ROOT/'experiments/four_card_ternary72/inputs.json';old=json.loads(path.read_bytes());elements=[(z,tuple(p))for z,p in old['group']];idx={g:i for i,g in enumerate(elements)}
    def mul(a,b):
        z,p=elements[a];w,q=elements[b];return idx[((z+w)%3,tuple(p[q[i]]for i in range(4)))]
    table=[[mul(a,b)for b in range(72)]for a in range(72)];e=idx[(0,(0,1,2,3))];A=idx[(old['A'][0],tuple(old['A'][1]))];B=old['models'][0]['choices'][0]
    ordB=1;x=B
    while x!=e:x=table[x][B];ordB+=1
    for case in cases:
        g=groups[case['group']]
        for a,b,f in case['candidates']:
            if g.orders[a]!=12 or g.orders[b]!=ordB:continue
            mapping={e:g.e};used={g.e:e};todo=[e];bad=False
            for x in todo:
                for s,t in [(A,a),(B,b)]:
                    y=table[x][s];z=g.T[mapping[x]][t]
                    if (y in mapping and mapping[y]!=z)or(z in used and used[z]!=y):bad=True;break
                    if y not in mapping:mapping[y]=z;used[z]=y;todo.append(y)
                if bad:break
            if not bad and len(mapping)==72:
                assert all(mapping[table[x][y]]==g.T[mapping[x]][mapping[y]]for x in range(72)for y in range(72))
                return dict(group=g.id,mapping=[mapping[x]for x in range(72)],previous_sha256=sha(path))
    raise AssertionError('known S4xC3 group not recognized')
def main():
    start=time.monotonic();catalogue=json.loads((HERE/'catalogue.json').read_bytes());assert catalogue['count']==50 and len(catalogue['groups'])==50
    assert [r['id']for r in catalogue['groups']]==[[72,i]for i in range(1,51)]
    groups={r['id'][1]:Group(r)for r in catalogue['groups']};models=[];inventory=[]
    for i,g in groups.items():
        Aclasses=g.classes([x for x,o in enumerate(g.orders)if o>=7]);Hclasses=g.subgroups3();selected=[]
        for H in Hclasses:
            if not H['normal']:
                case=build_case(g,H,Aclasses);selected.append(len(models));models.append(case)
        inventory.append(dict(group=i,orders=g.orders,Aclasses=Aclasses,Hclasses=Hclasses,cases=selected))
    eligible=[c for c in models if c['candidates']];assert len(eligible)>=2
    iso=known_isomorphism(groups,eligible)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=raw(rows);nodes=component(maps);assert len(nodes)==23
    sources=[fixture(groups[c['group']],c,nodes,804000+j)for j,c in enumerate((eligible[0],eligible[-1]))]
    source_fits=[]
    for src in sources:
        fits=[fit_case(src['maps'],component(src['maps']),case)for case in models if case['group']==src['group']]
        assert any(f['hits']for f in fits);source_fits.append(fits)
    inputs=dict(nodes=nodes,maps=maps,inventory=inventory,models=models,sources=sources)
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    actual=[];complete=True
    for j,case in enumerate(models):
        if time.monotonic()-start>120:complete=False;break
        actual.append(fit_case(maps,nodes,case))
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'SOURCES.md',HERE/'export.g',HERE/'catalogue.json',HERE/'run.py',HERE/'inputs.json',ROOT/'experiments/four_card_ternary72/inputs.json']
    result=dict(complete=complete,known_isomorphism=iso,sources=source_fits,actual=actual,seconds=time.monotonic()-start,
                hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(complete=complete,groups=50,subgroup_cases=len(models),eligible_cases=len(eligible),candidate_pairs=sum(len(c['candidates'])for c in models),
                         source_hits=[sum(len(f['hits'])for f in fs)for fs in source_fits],actual_roots=sum(len(f['records'])for f in actual),
                         actual_hits=sum(len(f['hits'])for f in actual),known_s4c3_group=iso['group'],seconds=result['seconds']),indent=2))
if __name__=='__main__':main()
