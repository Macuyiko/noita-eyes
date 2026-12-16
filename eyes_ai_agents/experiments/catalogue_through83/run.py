import hashlib,importlib.util,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
dependency=ROOT/'experiments/catalogue72/run.py'
spec=importlib.util.spec_from_file_location('base',dependency);base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
sha=base.sha
class Group(base.Group):
    def cosets(self,H):
        unseen=set(range(self.n));points=[];index={}
        while unseen:
            g=min(unseen);c=sorted({self.T[g][h]for h in H});i=len(points);points.append(c)
            for x in c:index[x]=i
            unseen-=set(c)
        assert len(points)==self.n//3
        return points,[[index[self.T[g][c[0]]]for c in points]for g in range(self.n)]
def build_case(g,Hrec,Aclasses):
    points,actions=g.cosets(Hrec['H']);Fs=sorted({x for H in Hrec['conjugates']for x in H if x!=g.e});choices=[]
    for cls in Aclasses:
        A=cls[0]
        for F in Fs:
            B=g.T[g.inv[A]][F]
            if g.orders[B]>=4 and len(g.closure([A,B]))==g.n:choices.append([A,B,F])
    return dict(group=[g.n,g.id],H=Hrec['H'],points=points,actions=actions,candidates=choices)
def fit(maps,nodes,case):
    ops=[]
    for m in maps:ops.extend([m,{y:x for x,y in m.items()}])
    size=len(case['points']);records=[];hits=[]
    for ci,(A,B,F)in enumerate(case['candidates']):
        aa,bb=case['actions'][A],case['actions'][B];perms=[aa,[aa.index(i)for i in range(size)],bb,[bb.index(i)for i in range(size)]]
        for root in range(size):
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
            record=dict(candidate=ci,root=root,assigned=q,failure=failure);records.append(record)
            if failure is None:assert set(q)==set(nodes);hits.append(record)
    return dict(group=case['group'],H=case['H'],records=records,hits=hits)
def fixture(g,case,nodes,seed):
    rng=random.Random(seed);size=len(case['points']);labels=nodes+[x for x in range(83)if x not in nodes][:size-len(nodes)]
    chart=dict(zip(labels,rng.sample(range(size),size)));inv={v:k for k,v in chart.items()};r=rng.randrange(g.n)
    gens=[g.conjugate(x,r)for x in case['candidates'][0][:2]]
    maps=[{x:inv[case['actions'][p][v]]for x,v in chart.items()}for p in gens]
    assert len(base.component(maps))==size
    return dict(group=[g.n,g.id],seed=seed,chart=chart,generators=gens,maps=maps)
def main():
    start=time.monotonic();cat=json.loads((HERE/'catalogue.json').read_bytes());assert cat['orders']==[75,78,81]
    assert [r['id']for r in cat['groups']]==[[n,i]for n,count in zip(cat['orders'],cat['counts'])for i in range(1,count+1)]
    groups={tuple(r['id']):Group(r)for r in cat['groups']};models=[];inventory=[]
    for ident,g in groups.items():
        ac=g.classes([x for x,o in enumerate(g.orders)if o>=7]);hc=g.subgroups3();selected=[]
        for H in hc:
            if not H['normal']:selected.append(len(models));models.append(build_case(g,H,ac))
        inventory.append(dict(group=ident,orders=g.orders,Aclasses=ac,Hclasses=hc,cases=selected))
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=base.raw(rows);nodes=base.component(maps);assert len(nodes)==23
    eligible=[c for c in models if c['candidates']];sources=[];sourcefits=[]
    if eligible:
        for j,c in enumerate((eligible[0],eligible[-1])):
            src=fixture(groups[tuple(c['group'])],c,nodes,810000+j);sources.append(src)
            fs=[fit(src['maps'],base.component(src['maps']),m)for m in models if m['group']==src['group']]
            assert any(f['hits']for f in fs);sourcefits.append(fs)
    else:
        old=json.loads((ROOT/'experiments/catalogue72/inputs.json').read_bytes());known=old['sources']
        for src in known:
            cs=[dict(c,group=[72,c['group']])for c in old['models']if c['group']==src['group']]
            ms=[{int(k):v for k,v in m.items()}for m in src['maps']];fs=[fit(ms,base.component(ms),c)for c in cs]
            assert any(f['hits']for f in fs);sources.append(dict(src,group=[72,src['group']],reused_N804=True));sourcefits.append(fs)
    actual=[];complete=True
    for c in models:
        if time.monotonic()-start>=120:complete=False;break
        actual.append(fit(maps,nodes,c))
    inputs=dict(nodes=nodes,maps=maps,inventory=inventory,models=models,sources=sources)
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'export.g',HERE/'catalogue.json',HERE/'run.py',HERE/'inputs.json',dependency]
    result=dict(complete=complete,sources=sourcefits,actual=actual,seconds=time.monotonic()-start,
        arithmetic_survivors=[m for m in range(75,84)if any(m%n==0 and m//n>=3 for n in range(23,m+1))],
        hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(complete=complete,counts=cat['counts'],groups=len(groups),subgroup_cases=len(models),eligible_cases=len(eligible),
        pairs=sum(len(c['candidates'])for c in models),roots=sum(len(f['records'])for f in actual),hits=sum(len(f['hits'])for f in actual),
        source_hits=[sum(len(f['hits'])for f in fs)for fs in sourcefits],seconds=result['seconds']),indent=2))
if __name__=='__main__':main()
