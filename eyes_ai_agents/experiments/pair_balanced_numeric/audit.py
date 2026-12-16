"""Independent graph/cut/source/oracle audit; standard library only."""
import hashlib
from collections import Counter
import importlib.util
import itertools
import json
from pathlib import Path
import re
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
spec=importlib.util.spec_from_file_location('independent_source',ROOT/'experiments/pair_matching_search/audit.py')
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def maps(value):return [{int(k):v for k,v in m.items()} for m in value]
def edge(rows,a,b):return (rows[a]>>b)&1

def graph_check(record,direct,n,total):
    included=set(record['included']);rows=[0]*total
    assert len(included)==n*(n-1)//2
    for a,b in record['edges']:
        assert a<b and a in included and b in included and not edge(rows,a,b)
        rows[a]|=1<<b;rows[b]|=1<<a
    assert all(row.bit_count()==(2*(n-2) if a in included else 0) for a,row in enumerate(rows))
    for m in direct:
        assert len(set(m.values()))==len(m)
        for a,b in m.items():assert (a in included)==(b in included)
        for (a,b),(c,d) in itertools.combinations(m.items(),2):assert edge(rows,a,c)==edge(rows,b,d)
    return included,rows

def claw_value(rows,center,leaves):
    a,b,c=leaves
    return edge(rows,center,a)+edge(rows,center,b)+edge(rows,center,c)-edge(rows,a,b)-edge(rows,a,c)-edge(rows,b,c)

def gram_terms(vector):
    support=[i for i,v in enumerate(vector) if v]
    return [(i,2*vector[i]**2) for i in support],[(a,b,2*vector[a]*vector[b]) for a,b in itertools.combinations(support,2)]
def gram_value(included,rows,terms):
    diag,off=terms
    return sum(c for i,c in diag if i in included)+sum(c for a,b,c in off if edge(rows,a,b))

def lift_exists(chart,direct,n):
    for m in direct:
        domains=[set(range(n)) for _ in range(n)]
        for a,b in m.items():
            if a not in chart:continue
            for v in chart[a]:domains[v]&=set(chart[b])
        def visit(remaining,used):
            if not remaining:return True
            v=min(remaining,key=lambda v:len(domains[v]-used))
            return any(visit(remaining-{v},used|{w}) for w in domains[v]-used)
        if not visit(set(range(n)),set()):return False
    return True

def possible_readout(included,rows,direct,n):
    included=sorted(included)
    if n==4:
        for pairs in itertools.permutations(itertools.combinations(range(4),2)):
            chart=dict(zip(included,pairs))
            if any(bool(set(chart[a])&set(chart[b]))!=bool(edge(rows,a,b)) for a,b in itertools.combinations(included,2)):continue
            if lift_exists(chart,direct,n):return True
        return False
    # Full pair-graph inversion from its uniquely identifiable12-eye stars.
    stars=set()
    for a,b in itertools.combinations(included,2):
        if not edge(rows,a,b):continue
        common=[c for c in included if edge(rows,a,c) and edge(rows,b,c)]
        if len(common)!=n-2:return False
        isolated=[c for c in common if not any(edge(rows,c,d) for d in common if c!=d)]
        if len(isolated)!=1:return False
        clique=[c for c in common if c not in isolated]
        if any(not edge(rows,c,d) for c,d in itertools.combinations(clique,2)):return False
        stars.add(frozenset(clique+[a,b]))
    stars=sorted(stars,key=lambda s:tuple(sorted(s)))
    if len(stars)!=n or any(len(s)!=n-1 for s in stars):return False
    chart={a:tuple(i for i,s in enumerate(stars) if a in s) for a in included}
    if sorted(chart.values())!=list(itertools.combinations(range(n),2)):return False
    if any(bool(set(chart[a])&set(chart[b]))!=bool(edge(rows,a,b)) for a,b in itertools.combinations(included,2)):return False
    return lift_exists(chart,direct,n)

def truth_graph(positions,n):
    pairs=list(itertools.combinations(range(n),2));included={i for i,p in enumerate(positions) if p>=0};rows=[0]*len(positions)
    for a,b in itertools.combinations(sorted(included),2):
        if set(pairs[positions[a]])&set(pairs[positions[b]]):rows[a]|=1<<b;rows[b]|=1<<a
    return included,rows

def check_result(result,direct,name,truth=None):
    n,total=result['cards'],result['total'];assert result['direct_sha256']==A.digest(direct)
    assert (result['seed'],result['hints'],result['workers'])==(686,0,16 if n==13 else 1)
    assert result['budget']==(600 if n==13 else 10) and result['cut_limit']==2048
    assert result['selection']=='round_robin' and result['presolve_policy']=='first_call_only'
    previous=[];no_goods=[];claws=grams=0;phases=[];centers=Counter()
    truth_state=truth_graph(truth,n) if truth is not None else None
    for i,r in enumerate(result['trace']):
        assert r['iteration']==i and r['variables']==result['base_variables']
        log=HERE/r['log'];text=log.read_text(encoding='utf-8');assert sha(log)==r['log_sha256']
        assert 'random_seed: 686' in text and f'num_workers: {result["workers"]}' in text
        flag=re.search(r'cp_model_presolve: (true|false)',text)
        assert flag and (flag[1]=='true')==(i==0)==r['presolve_enabled']
        phase=re.search(r'Starting search at ([0-9.]+)s with ([0-9]+) workers',text)
        assert r['search_start_seconds']==(float(phase[1]) if phase else None)
        if phase:assert int(phase[2])==result['workers']
        for field in ['branches','conflicts']:assert int(re.findall(r'(?m)^'+field+r':\s*(\d+)',text)[-1])==r[field]
        assert re.findall(r'(?m)^status:\s*(\w+)',text)[-1]==r['status']
        size=re.search(r'Presolved satisfaction model.*?#Variables:\s*([0-9\x27]+)',text,re.S)
        observed_size=int(size[1].replace("'",'')) if size else None
        assert r['presolved_variables']==observed_size
        phases.append(dict(iteration=i,presolve_enabled=r['presolve_enabled'],search_start_seconds=r['search_start_seconds'],presolved_variables=observed_size))
        if 'edges' not in r:
            assert r['status'] not in ['OPTIMAL','FEASIBLE'] and not r['cuts'];continue
        included,rows=graph_check(r,direct,n,total);fingerprint=(tuple(sorted(included)),tuple(rows))
        assert fingerprint not in no_goods
        for kind,c in previous:
            if kind=='claw':assert claw_value(rows,c[0],c[1])<=2
            else:assert gram_value(included,rows,c)>=0
        used=set()
        for cut in r['cuts']:
            if cut['kind']=='claw':
                center,leaves=cut['center'],cut['leaves'];assert leaves==sorted(leaves) and len(set(leaves+[center]))==4
                assert claw_value(rows,center,leaves)==3
                previous.append(('claw',(center,leaves)));claws+=1;centers[center]+=1
                if truth_state is not None:assert claw_value(truth_state[1],center,leaves)<=2
            else:
                assert cut['kind']=='gram';v=cut['vector'];support={i for i,x in enumerate(v) if x}
                assert len(v)==total and len(support)==cut['support'] and not support&used;used|=support
                terms=gram_terms(v);value=gram_value(included,rows,terms);assert value==cut['value']<0
                previous.append(('gram',terms));grams+=1
                if truth_state is not None:
                    pairs=list(itertools.combinations(range(n),2));sums=[sum(v[a] for a,p in enumerate(truth) if p>=0 and card in pairs[p]) for card in range(n)]
                    assert gram_value(*truth_state,terms)==sum(x*x for x in sums)>=0
        if r.get('no_good'):
            assert not r['cuts'] and not possible_readout(included,rows,direct,n);no_goods.append(fingerprint)
            if truth_state is not None:assert fingerprint!=(tuple(sorted(truth_state[0])),tuple(truth_state[1]))
        if i%50==0 and n==13:print(json.dumps(dict(auditing=name,candidate=i,prior_constraints=len(previous))),flush=True)
    assert (claws,grams,len(no_goods))==(result['claw_cuts'],result['gram_cuts'],result['no_goods'])
    assert result['branches']==sum(r['branches'] for r in result['trace']) and result['conflicts']==sum(r['conflicts'] for r in result['trace'])
    if result['status']=='WITNESS':
        chart=result['chart'];perms=result['permutations'];pairs=list(itertools.combinations(range(n),2))
        positions=[pairs.index(tuple(p)) if p is not None else -1 for p in chart];A.replay(direct,positions,perms,n)
    else:assert 'chart' not in result
    if truth is not None:assert result['status']!='NATIVE_INFEASIBLE'
    return dict(candidates=len(result['trace']),graphs=sum('edges' in r for r in result['trace']),phases=phases,claws=claws,grams=grams,no_goods=len(no_goods),
                claw_center_histogram=dict(sorted(centers.items())),before_search_seconds=sum(r['search_start_seconds'] or 0 for r in result['trace']),
                native_seconds=sum(r['native_seconds'] for r in result['trace']))

def main():
    start=time.perf_counter();receipt=read('result.json')
    for name,h in receipt['hashes'].items():assert sha(ROOT/name)==h,name
    tiny=read('preflight.json');assert len(tiny)==8;tiny_charts=0
    for i,c in enumerate(tiny):
        direct=maps(c['direct']);valid=0
        for positions in itertools.permutations(range(6)):
            if A.brute_error(positions,direct,4)==0:valid+=1
            tiny_charts+=1
        assert bool(valid)==c['expected']==(i<4)
        assert (c['result']['status']=='WITNESS')==bool(valid)
        check_result(c['result'],direct,f'tiny{i}')
    source=read('paired_source.json');sizes=[len(m) for m in source['direct'][:3]]
    assert source==json.loads((ROOT/'experiments/pair_linear_graph/source.json').read_bytes())
    chart,cards,aux,full,direct,cycle=A.regenerate(686000,sizes)
    assert (chart,cards,aux,full,direct,cycle)==(source['positions'],source['permutations'],source['auxiliary_permutations'],maps(source['full']),maps(source['direct']),source['stutter_cycle'])
    assert source['seed']==686000 and A.digest(chart)==source['chart_sha256'] and A.digest(direct)==source['direct_sha256']
    A.replay(direct,chart,cards,13);fit=read('paired_fit.json');detail=check_result(fit,direct,'paired',chart)
    fresh=read('fresh_source.json');generated=A.regenerate(688000,[len(m) for m in fresh['direct'][:3]])
    assert generated==(fresh['positions'],fresh['permutations'],fresh['auxiliary_permutations'],maps(fresh['full']),maps(fresh['direct']),fresh['stutter_cycle'])
    paired_pass=fit['status']=='WITNESS';assert receipt['paired_pass']==paired_pass and receipt['fresh_admitted']==paired_pass
    fresh_fit=None;fresh_detail=None
    if paired_pass:
        fresh_fit=read('fresh_fit.json');fresh_detail=check_result(fresh_fit,maps(fresh['direct']),'fresh',fresh['positions'])
    else:assert not (HERE/'fresh_fit.json').exists()
    gate=paired_pass and fresh_fit is not None and fresh_fit['status']=='WITNESS'
    assert receipt['source_gate']==gate and receipt['target_admitted']==gate
    target_detail=None
    if gate:target_detail=check_result(read('target_fit.json'),A.actual(),'target')
    else:assert not (HERE/'target_fit.json').exists()
    out=dict(status='PASS',seconds=time.perf_counter()-start,tiny_chart_assignments=tiny_charts,source_gate=gate,paired_status=fit['status'],paired=detail,fresh=fresh_detail,target=target_detail,
             result_sha256=sha(HERE/'result.json'),audit_code_sha256=sha(HERE/'audit.py'),helper_sha256=sha(Path(A.__file__)))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k not in ['paired','fresh','target']}),flush=True)

if __name__=='__main__':main()
