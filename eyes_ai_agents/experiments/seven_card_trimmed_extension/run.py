import importlib.util,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
dep=ROOT/'experiments/seven_card_policy_extension/run.py';spec=importlib.util.spec_from_file_location('extension',dep);ext=importlib.util.module_from_spec(spec);spec.loader.exec_module(ext)
sha=ext.sha
def main():
    begin=time.monotonic();corpus=ROOT/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    windows=[('E4',69,102,'W4',72),('W1',30,57,'E2',35),('E2',40,71,'E2',75),('E1',34,50,'W1',34)]
    maps=[dict(zip(rows[a][s:e],rows[b][t:t+e-s]))for a,s,e,b,t in windows];base,extra=maps[:2],maps[2:]
    priorpath=ROOT/'experiments/seven_card_strong_pair/result.json';prior=json.loads(priorpath.read_bytes());cores=prior['actual']['hits']
    old=ext.core.maps(rows);nodes=ext.core.component(base)
    assert len(nodes)==23 and all({x:y for x,y in a.items()if x in nodes}=={x:y for x,y in b.items()if x in nodes}for a,b in zip(base,old))
    f=ext.core.fit(base,nodes,time.monotonic()+120)
    normalized=lambda hits:{(h['A'],h['B'],h['root'],tuple(sorted((int(k),v)for k,v in h['chart'].items())))for h in hits}
    assert f['complete']and normalized(f['hits'])==normalized(cores)and f['counts']==prior['actual']['counts']
    sources=[ext.fresh(813000+i,i)for i in range(2)];sourcefits=[]
    for src in sources:
        corefit=ext.core.fit(src['maps'],ext.core.component(src['maps']),time.monotonic()+120);assert corefit['complete']and corefit['hits']
        fits={}
        for name,idx in [('H1',[0]),('S',[1]),('H1S',[0,1])]:
            fits[name]=ext.extensions(corefit['hits'],src['maps'],[src['extra'][i]for i in idx],time.monotonic()+120)
            assert fits[name]['complete']and fits[name]['hits']
        sourcefits.append(dict(core=corefit,extensions=fits))
    inp=dict(maps=base,extra=extra,sources=sources)
    (HERE/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n');actual={}
    for name,idx in [('H1',[0]),('S',[1]),('H1S',[0,1])]:
        actual[name]=ext.extensions(cores,base,[extra[i]for i in idx],time.monotonic()+120)
        print(name,'complete',actual[name]['complete'],'hits',len(actual[name]['hits']),
            'component',len(ext.core.component(base+[extra[i]for i in idx])),flush=True)
    paths=[corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'inputs.json',dep,ROOT/'experiments/seven_card_strong_pair/run.py',priorpath]
    result=dict(sources=sourcefits,actual=actual,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
