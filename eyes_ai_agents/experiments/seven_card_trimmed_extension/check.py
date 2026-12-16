import hashlib,importlib.util,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
dep=ROOT/'experiments/seven_card_policy_extension/check.py';spec=importlib.util.spec_from_file_location('audit',dep);audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
def main():
    begin=time.monotonic();inp=json.loads((HERE/'inputs.json').read_bytes());rec=json.loads((HERE/'result.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=[]
    for a,s,e,b,t in [('E4',69,102,'W4',72),('W1',30,57,'E2',35),('E2',40,71,'E2',75),('E1',34,50,'W1',34)]:
        m={}
        for i in range(s,e):x,y=rows[a][i],rows[b][t+i-s];assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);maps.append(m)
    base,extra=maps[:2],maps[2:]
    assert base==[{int(k):v for k,v in m.items()}for m in inp['maps']]and extra==[{int(k):v for k,v in m.items()}for m in inp['extra']]
    actions,orders,reps=audit.actions();relations=audit.collections.defaultdict(set)
    for g,p in enumerate(actions):
        for x,y in enumerate(p):relations[x,y].add(g)
    prior=json.loads((ROOT/'experiments/seven_card_strong_pair/result.json').read_bytes());counts,hits=audit.ind.search(base,actions,reps,orders)
    assert counts==prior['actual']['counts']and hits==audit.ind.saved_hits(prior['actual'])and len(hits)==6198
    sourcehits=[];policies=[('H1',[0]),('S',[1]),('H1S',[0,1])]
    for src,fit in zip(inp['sources'],rec['sources'],strict=True):
        q={int(k):v for k,v in src['chart'].items()};sm=[{int(k):v for k,v in m.items()}for m in src['maps']];em=[{int(k):v for k,v in m.items()}for m in src['extra']]
        assert audit.digest(dict(chart=q,generators=src['generators']+src['extra_actions']))==src['extension_key_sha256']
        for m,g in zip(sm+em,src['generators']+src['extra_actions']):assert all(q[y]==actions[g][q[x]]for x,y in m.items())
        c,h=audit.ind.search(sm,actions,reps,orders);assert fit['core']['complete']and c==fit['core']['counts']and h==audit.ind.saved_hits(fit['core'])
        summary={}
        for name,idx in policies:
            c,h=audit.audit_extensions(fit['core']['hits'],sm,[em[i]for i in idx],actions,relations);saved=fit['extensions'][name]
            assert saved['complete']and c==saved['counts']and h==audit.normalized_hits(saved)and len(h)==len(saved['hits'])>0;summary[name]=len(h)
        sourcehits.append(summary)
    actual={}
    for name,idx in policies:
        c,h=audit.audit_extensions(prior['actual']['hits'],base,[extra[i]for i in idx],actions,relations);saved=rec['actual'][name]
        assert saved['complete']and c==saved['counts']and h==audit.normalized_hits(saved)and not h
        actual[name]=dict(hits=0,tried=[sum(r['stages'][j]['tried']for r in c)for j in range(len(idx))],component=len(audit.ind.connected(base+[extra[i]for i in idx])))
    result=dict(passed=True,actual=actual,source_hits=sourcehits,core_count=6198,result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),
        independent_extension_auditor_sha256=sha(dep),independent_core_auditor_sha256=sha(ROOT/'experiments/seven_card_strong_pair/check.py'),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
