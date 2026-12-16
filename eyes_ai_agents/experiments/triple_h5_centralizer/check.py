"""Independent CNF regeneration, supplied-key checks and order-three consequences."""
import collections,gzip,hashlib,importlib.util,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HP=ROOT/'experiments/triple_h5_joint/check.py'
spec=importlib.util.spec_from_file_location('h5_prior_auditor',HP);prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pairs(p):
    stationary=[i for i,j in enumerate(p) if i==j];moved=[i for i,j in enumerate(p) if i!=j]
    out=[]
    for part in ([x for x in stationary if x in (0,1,2)],[x for x in stationary if x not in (0,1,2)]):
        out.extend(zip(part[:-1],part[1:]))
    if len(set(moved)&{0,1,2}) in (0,3):out.extend((min(moved),b) for b in moved if b!=min(moved))
    return list(out)
def lex_clauses(a,b,eq):
    out=[[eq[0]]]
    for x,y,e,f in zip(a,b,eq,eq[1:]):
        out.extend([[-e,-x,y],[-f,e],[-f,-x,y],[-f,x,-y],[-e,-x,-y,f],[-e,x,y,f]])
    return out
def regenerate(maps,p):
    top,clauses,counters=prior.regen.regenerate(9,maps,p);chains=[]
    for a,b in pairs(p):
        eq=list(range(top+1,top+86));top+=85
        av=[1+84*84+i*9+a for i in range(84)];bv=[1+84*84+i*9+b for i in range(84)]
        clauses+=lex_clauses(av,bv,eq);chains.append((a,b,eq))
    return top,clauses,counters,chains
def tiny_circuit():
    clauses=lex_clauses([1,2,3,4],[5,6,7,8],[9,10,11,12,13]);checked=0
    for a in itertools.product((False,True),repeat=4):
        for b in itertools.product((False,True),repeat=4):
            models=0
            for eq in itertools.product((False,True),repeat=5):
                values=(False,)+a+b+eq
                models+=all(any(values[abs(l)]==(l>0) for l in c) for c in clauses)
            assert models==int(a<=b);checked+=32
    return checked
def assignment(src,counters,chains,top):
    chart=src['chart'];actions=src['actions'];ms=prior.masks(9);values=[False]*(top+1)
    for x,m in enumerate(chart):
        values[1+x*84+ms.index(m)]=True
        for c in range(9):values[1+84*84+x*9+c]=bool(m>>c&1)
    for j,p in enumerate(actions[:-1]):
        for a,b in enumerate(p):values[1+84*84+84*9+j*81+a*9+b]=True
    for v,ls in counters:values[v]=any(values[l] for l in ls)
    for a,b,eq in chains:
        equal=True
        for i,e in enumerate(eq):
            values[e]=equal
            if i<84:equal=equal and bool(chart[i]>>a&1)==bool(chart[i]>>b&1)
    return values
def forced_pairs(maps):
    adj=collections.defaultdict(set)
    for m in maps:
        for x,y in itertools.combinations(m,2):
            a,b=tuple(sorted((x,y))),tuple(sorted((m[x],m[y])))
            adj[a].add(b);adj[b].add(a)
    s=maps[-1];seed={tuple(sorted((x,y))) for x,y in s.items() if x!=y}
    for x,y in s.items():
        if x!=y and y in s and s[y]!=x:seed.add(tuple(sorted((x,s[y]))))
    reached=set(seed);todo=list(seed)
    for pair in todo:
        for new in adj[pair]-reached:reached.add(new);todo.append(new)
    return sorted(reached)
def main():
    result=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,raw.values()))==1036
    trace=prior.physical(raw);maps=[]
    previous_inputs=json.loads((ROOT/'experiments/triple_h5_joint/inputs.json').read_bytes())
    for a,s,e,b,t in previous_inputs['windows']:
        m={}
        for k in range(e-s):
            for x,y in zip(trace[a][s+k],trace[b][t+k]):assert m.get(x,y)==y;m[x]=y
        maps.append(m)
    assert maps==[{int(k):v for k,v in m.items()} for m in inp['actual']]
    small=tiny_circuit();source_checks=[]
    for src,rec in zip(inp['sources'],result['sources']):
        ms=[{int(k):v for k,v in m.items()} for m in src['maps']];prior.witness(ms,src)
        top,clauses,counters,chains=regenerate(ms,src['actions'][-1]);values=assignment(src,counters,chains,top)
        assert all(any(values[abs(l)]==(l>0) for l in c) for c in clauses)
        encoded=gzip.open(HERE/(rec['name']+'.cnf.gz'),'rb').read();assert hashlib.sha256(encoded).hexdigest()==rec['cnf_sha256']
        nt,nc=prior.regen.parse(encoded);assert nt==top==rec['variables'] and nc==clauses and len(nc)==rec['clauses']
        if rec['status']=='SAT':
            signed=set(json.loads((HERE/(rec['name']+'.model.json')).read_bytes()))
            assert sha(HERE/(rec['name']+'.model.json'))==rec['model_sha256'] and all(any(l in signed for l in c) for c in clauses)
            prior.witness(ms,rec['witness'])
        for x,y in forced_pairs(ms):assert (src['chart'][x]&src['chart'][y]).bit_count()==2
        source_checks.append(dict(name=rec['name'],status=rec['status'],known_assignment_passed=True))
    assert result['actual']==[] and [r['status'] for r in result['sources']]==['UNKNOWN','SAT']
    # Bind all five old checked proofs and classify their fixed actions.
    previous=json.loads((ROOT/'experiments/triple_h5_joint/result.json').read_bytes())
    audit=json.loads((ROOT/'experiments/triple_h5_joint/audit.json').read_bytes())
    certified={int(r['name'][6:]) for r in audit['proofs'] if r['status']=='CHECKED_UNSAT'}
    assert certified=={1,3,5,6,8}
    for i,rec in enumerate(previous['actual']):
        typ=prior.cardtype(rec['last']);has4=4 in typ
        assert has4==(i in certified)
        if has4:assert sha(ROOT/'experiments/triple_h5_joint'/(rec['name']+'.drup'))==rec['proof_sha256']
    for key,p in inp['cases'].items():
        assert prior.cardtype(p)==[1,1,1,1,1,1,3]
        ms=prior.masks(9);perm={m:prior.image(m,p) for m in ms};fixed=[m for m in ms if perm[m]==m]
        assert len(fixed)==21
        assert all(perm[perm[perm[m]]]==m for m in ms)
        assert all((m&perm[m]).bit_count()==2 for m in ms if perm[m]!=m)
    s=maps[-1];assert s[52]==27 and s[27]==21
    forced=forced_pairs(maps);assert len(forced)==11
    out=dict(passed=True,actual_search='UNRUN_RECOVERY_GATE_FAILED',sources=source_checks,lex_boolean_assignments=small,
             conditional_stutter_order=3,forced_missing_slot_edge=[21,52],forced_intersection2_pairs=forced,
             hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [HERE/'check.py',HERE/'result.json',HERE/'inputs.json',HP]})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
