"""Independent set-valued action filtering and DFS chart extension census."""
import collections,hashlib,importlib.util,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
indpath=ROOT/'experiments/seven_card_strong_pair/check.py';spec=importlib.util.spec_from_file_location('ind',indpath)
ind=importlib.util.module_from_spec(spec);spec.loader.exec_module(ind)
def actions():
    slots=[t for abc in itertools.combinations(range(7),3)for t in [abc,(abc[0],abc[2],abc[1])]];lookup={}
    for i,s in enumerate(slots):
        for r in [s,s[1:]+s[:1],s[2:]+s[:2]]:lookup[r]=i
    ps=list(itertools.permutations(range(7)));out=[]
    for p in ps:
        for f in [0,1]:
            images=[]
            for s in slots:
                t=tuple(p[x]for x in s);images.append(lookup[t[::-1]if f else t])
            out.append(images)
    orders=[ind.order(p)for p in out];reps={}
    for i,p in enumerate(ps):
        for f in [0,1]:reps.setdefault((ind.signature(p),f),2*i+f)
    return out,orders,sorted(a for a in reps.values()if orders[a]>=7)
def normalized_hits(rec):return {(h['core'],tuple(h['actions']),tuple(sorted((int(k),v)for k,v in h['chart'].items())))for h in rec['hits']}
def audit_extensions(cores,base,extra,act,relations):
    inv=[[p.index(i)for i in range(70)]for p in act];allactions=set(range(10080));counts=[];hits=set()
    def propagate(q,ms,gens):
        q=q.copy();used=set(q.values());pending=list(q);ops=[]
        for m,g in zip(ms,gens):ops.extend([(m,act[g]),({y:x for x,y in m.items()},inv[g])])
        while pending:
            x=pending.pop()
            for m,p in ops:
                if x not in m:continue
                y=m[x];z=p[q[x]]
                if y in q:
                    if q[y]!=z:return None
                elif z in used:return None
                else:q[y]=z;used.add(z);pending.append(y)
        assert set(q)==ind.connected(ms);return q
    for ci,h in enumerate(cores):
        levels=[({int(k):v for k,v in h['chart'].items()},[])];stages=[]
        for index,m in enumerate(extra):
            new=[];tried=0
            for q,gens in levels:
                constraints=[relations[q[x],q[y]]for x,y in m.items()if x in q and y in q]
                if constraints:
                    constraints.sort(key=len);allowed=constraints[0].copy()
                    for c in constraints[1:]:allowed.intersection_update(c)
                else:allowed=allactions
                for a in sorted(allowed):
                    tried+=1;chart=propagate(q,base+extra[:index+1],[h['A'],h['B']]+gens+[a])
                    if chart is not None:new.append((chart,gens+[a]))
            levels=new;stages.append(dict(tried=tried,survived=len(new)))
        counts.append(dict(core=ci,stages=stages))
        for q,gens in levels:hits.add((ci,tuple(gens),tuple(sorted(q.items()))))
    return counts,hits
def main():
    begin=time.monotonic();inp=json.loads((HERE/'inputs.json').read_bytes());rec=json.loads((HERE/'result.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    priorpath=ROOT/'experiments/seven_card_strong_pair/result.json';prior=json.loads(priorpath.read_bytes());audit=json.loads((ROOT/'experiments/seven_card_strong_pair/audit.json').read_bytes())
    assert inp['core_source_sha256']==sha(priorpath)==audit['result_sha256']and audit['passed']
    assert inp['core_audit_sha256']==sha(ROOT/'experiments/seven_card_strong_pair/audit.json')
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    windows=[('E4',68,102,'W4',71),('W1',29,57,'E2',34),('E2',39,71,'E2',74),('E1',34,50,'W1',34)]
    maps=[]
    for a,s,e,b,t in windows:
        m={}
        for i in range(s,e):x,y=rows[a][i],rows[b][t+i-s];assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);maps.append(m)
    base=maps[:2];extra=maps[2:]
    assert base==[{int(k):v for k,v in m.items()}for m in inp['maps']]and extra==[{int(k):v for k,v in m.items()}for m in inp['extra']]
    act,orders,reps=actions();relations=collections.defaultdict(set)
    for g,p in enumerate(act):
        for x,y in enumerate(p):relations[x,y].add(g)
    counts,hits=ind.search(base,act,reps,orders)
    assert prior['actual']['complete']and counts==prior['actual']['counts']and hits==ind.saved_hits(prior['actual'])and len(hits)==6198
    policies=[('H1',[0]),('S',[1]),('H1S',[0,1])];sourcehits=[]
    for src,fit in zip(inp['sources'],rec['sources'],strict=True):
        q={int(k):v for k,v in src['chart'].items()};sm=[{int(k):v for k,v in m.items()}for m in src['maps']];em=[{int(k):v for k,v in m.items()}for m in src['extra']]
        assert sorted(q.values())==list(range(70))and digest(dict(chart=q,generators=src['generators']+src['extra_actions']))==src['extension_key_sha256']
        for m,g in zip(sm+em,src['generators']+src['extra_actions']):assert all(q[y]==act[g][q[x]]for x,y in m.items())
        c,h=ind.search(sm,act,reps,orders);assert fit['core']['complete']and c==fit['core']['counts']and h==ind.saved_hits(fit['core'])
        result={}
        for name,indices in policies:
            c,h=audit_extensions(fit['core']['hits'],sm,[em[i]for i in indices],act,relations);saved=fit['extensions'][name]
            assert saved['complete']and c==saved['counts']and h==normalized_hits(saved)and len(h)==len(saved['hits'])>0;result[name]=len(h)
        sourcehits.append(result)
    results={}
    for name,indices in policies:
        c,h=audit_extensions(prior['actual']['hits'],base,[extra[i]for i in indices],act,relations);saved=rec['actual'][name]
        assert saved['complete']and c==saved['counts']and h==normalized_hits(saved)and not h
        results[name]=dict(hits=0,tried=[sum(r['stages'][j]['tried']for r in c)for j in range(len(indices))],component=len(ind.connected(base+[extra[i]for i in indices])))
    out=dict(passed=True,actual=results,source_hits=sourcehits,revalidated_core_count=6198,result_sha256=sha(HERE/'result.json'),
        checker_sha256=sha(Path(__file__)),independent_core_checker_sha256=sha(indpath),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
