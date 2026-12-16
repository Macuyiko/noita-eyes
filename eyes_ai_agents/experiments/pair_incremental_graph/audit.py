"""Independent threshold, CNF-extension, graph and incremental-trace audit."""
from collections import Counter
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import time
import preflight_audit as B

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
spec=importlib.util.spec_from_file_location('graph_checker',ROOT/'experiments/pair_linear_graph/audit.py')
Q=importlib.util.module_from_spec(spec);spec.loader.exec_module(Q);A=Q.A
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def maps(value):return [{int(k):v for k,v in m.items()} for m in value]

def primary(direct,n,total):
    pairs=list(itertools.combinations(range(total),2));neighbors={p:set() for p in pairs}
    for m in direct:
        for (a,b),(c,d) in itertools.combinations(m.items(),2):
            x=tuple(sorted((a,c)));y=tuple(sorted((b,d)));neighbors[x].add(y);neighbors[y].add(x)
    unseen=set(pairs);groups=[]
    while unseen:
        found={min(unseen)};todo=list(found)
        while todo:
            for p in neighbors[todo.pop()]-found:found.add(p);todo.append(p)
        unseen-=found;groups.append(found)
    groups.sort(key=min);roots=[min(g) for g in groups];adj={p:2+i for i,g in enumerate(groups) for p in g}
    active=list(range(len(groups)+2,len(groups)+2+total))
    return roots,adj,active

class Stream:
    def __init__(self,path):
        self.file=path.open('rb');self.count=0;self.bytes=0;self.hash=hashlib.sha256();self.units={}
    def take(self,expected):
        raw=self.file.readline();assert raw
        values=list(map(int,raw.split()));assert values[-1]==0 and values[:-1]==expected
        self.count+=1;self.bytes+=len(raw);self.hash.update(raw)
        if len(expected)==1:self.units.setdefault(abs(expected[0]),expected[0]>0)
    def snapshot(self,variables,nodes):return dict(variables=variables,nodes=nodes,clauses=self.count,cnf_bytes=self.bytes,cnf_sha256=self.hash.hexdigest())

def base_check(name,direct,n,total,result):
    roots,adj,active=primary(direct,n,total);ids=result['variable_ids']
    assert ids==dict(roots=[list(r) for r in roots],relations=list(range(2,len(roots)+2)),active=active)
    assert len(roots)==result['relation_classes']
    stream=Stream(HERE/(name+'.cnf'));stream.take([1])
    for v in range(2,active[-1]+1):stream.take([v,-v])
    _,components=A.auxiliaries(direct,total,total-n*(n-1)//2)
    assert sorted(map(len,components),reverse=True)==result['component_sizes']
    for c in components:
        if len(c)>total-n*(n-1)//2:
            for a in c:stream.take([active[a]])
    for m in direct:
        for a,b in m.items():stream.take([-active[a],active[b]]);stream.take([active[a],-active[b]])
    for a,b in itertools.combinations(range(total),2):stream.take([-adj[a,b],active[a]]);stream.take([-adj[a,b],active[b]])
    constraints=[([(a,1) for a in active],n*(n-1)//2,1),([(-a,1) for a in active],total-n*(n-1)//2,1)]
    for a in range(total):
        terms=[(adj[tuple(sorted((a,b)))],1) for b in range(total) if a!=b]
        constraints.extend([(terms,2*(n-2),active[a]),([(v,-c) for v,c in terms],-2*(n-2),active[a])])
    records=[json.loads(line) for line in (HERE/(name+'.pb.jsonl')).open()];iterator=iter(records);allnodes=[];nextvar=active[-1]
    with (HERE/(name+'.nodes.jsonl')).open() as nodefile:
        nodes=(json.loads(line) for line in nodefile)
        for terms,bound,guard in constraints:
            if abs(guard) in stream.units and stream.units[abs(guard)]!=(guard>0):continue
            record=next(iterator)
            assert (record['terms'],record['bound'],record['guard'])==([list(t) for t in terms],bound,guard)
            assert record['first_clause']==stream.count
            nextvar,newnodes=B.verify_threshold(record,nodes,stream.units,nextvar,len(allnodes),stream.take)
            allnodes.extend(newnodes);assert record['last_clause']==stream.count
        assert next(nodes,None) is None and next(iterator,None) is None
    assert stream.snapshot(nextvar,len(allnodes))==result['base']
    return stream,roots,adj,active,allnodes,nextvar

def source_extension(name,positions,n,roots,active,nodes,variables):
    pairs=list(itertools.combinations(range(n),2));values=bytearray(variables+1);values[1]=1
    for i,(a,b) in enumerate(roots,2):values[i]=int(positions[a]>=0 and positions[b]>=0 and bool(set(pairs[positions[a]])&set(pairs[positions[b]])))
    for label,var in enumerate(active):values[var]=int(positions[label]>=0)
    def truth(lit):return bool(values[abs(lit)])==(lit>0)
    for z,lit,low,high,level,remaining in nodes:values[z]=truth(high if truth(lit) else low)
    count=0
    with (HERE/(name+'.cnf')).open() as file:
        for line in file:
            clause=list(map(int,line.split()))[:-1];assert any(truth(lit) for lit in clause);count+=1
    return count

def fit_check(result,direct,name,catalogue,truth=None):
    assert result['direct_sha256']==A.digest(direct)
    n,total=result['cards'],result['total'];assert (result['workers'],result['solver_objects'],result['seed_override'],result['hints'])==(16 if n==13 else 1,1,None,0)
    assert result['solver_version']=='5.18.0' and result['budget']==(600 if n==13 else 10)
    stream,roots,adj,active,nodes,variables=base_check(name,direct,n,total,result)
    previous=[];nogoods=[];learned=set();claws=grams=pattern_count=0;centers=Counter()
    def add_clause(clause):
        key=tuple(sorted(set(clause)))
        if any(-x in key for x in key) or key in learned:return False
        stream.take(list(key));learned.add(key);return True
    for r in result['trace']:
        assert stream.snapshot(variables,len(nodes))==r['checkpoint']
        if 'edges' not in r:
            assert r['status']!='SAT' and not r['cuts'];continue
        included,rows=Q.graph_check(r,direct,n,total);fingerprint=(tuple(sorted(included)),tuple(rows));assert fingerprint not in nogoods
        for clause in previous:
            assert any((b in included if kind=='a' else bool(Q.edge(rows,b,c)))==(sign>0) for kind,b,c,sign in clause)
        used=set();newclauses=0
        for cut in r['cuts']:
            if cut['kind']=='claw':
                center,leaves=cut['center'],cut['leaves'];assert Q.claw_value(rows,center,leaves)==3
                clause=[-adj[tuple(sorted((center,a)))] for a in leaves]+[adj[a,b] for a,b in itertools.combinations(leaves,2)]
                assert add_clause(clause);claws+=1;centers[center]+=1
                previous.append([('e',*sorted((center,a)),-1) for a in leaves]+[('e',a,b,1) for a,b in itertools.combinations(leaves,2)])
            else:
                assert cut['kind']=='gram_patterns';support=cut['support'];v=cut['vector']
                assert support==[i for i,x in enumerate(v) if x] and not set(support)&used;used|=set(support)
                assert set(support)<=included
                assert Q.gram_value(included,rows,Q.gram_terms(v))==cut['value']<0
                pairs=list(itertools.combinations(support,2));mask=sum(1<<j for j,(a,b) in enumerate(pairs) if Q.edge(rows,a,b))
                assert mask==cut['observed_mask'] and cut['compiled_all_small']==(len(support)<=5)
                patterns=catalogue[str(len(support))] if len(support)<=5 else [mask];added=0
                for pattern in patterns:
                    clause=[-adj[a,b] if pattern>>j&1 else adj[a,b] for j,(a,b) in enumerate(pairs)]
                    if add_clause(clause):
                        added+=1;previous.append([('e',a,b,-1 if pattern>>j&1 else 1) for j,(a,b) in enumerate(pairs)])
                assert added==cut['added_clauses'];pattern_count+=added;grams+=1
        if r.get('no_good'):
            assert not r['cuts'] and not Q.possible_readout(included,rows,direct,n)
            primaryids=list(range(2,len(roots)+2))+active
            vals={var:bool(Q.edge(rows,*root)) for var,root in zip(range(2,len(roots)+2),roots)}
            vals.update({var:i in included for i,var in enumerate(active)})
            stream.take([-v if vals[v] else v for v in primaryids]);nogoods.append(fingerprint)
    assert stream.snapshot(variables,len(nodes))==result['final'] and not stream.file.read();stream.file.close()
    assert (claws,grams,pattern_count,len(nogoods))==(result['claw_cuts'],result['gram_supports'],result['gram_pattern_clauses'],result['no_goods'])
    extension_count=None
    if truth is not None:extension_count=source_extension(name,truth,n,roots,active,nodes,variables)
    if result['status']=='WITNESS':
        pairs=list(itertools.combinations(range(n),2));positions=[pairs.index(tuple(p)) if p is not None else -1 for p in result['chart']]
        A.replay(direct,positions,result['permutations'],n)
    else:assert 'chart' not in result
    if truth is not None:assert result['status']!='NATIVE_UNSAT'
    return dict(calls=len(result['trace']),graphs=sum('edges' in r for r in result['trace']),variables=variables,clauses=result['final']['clauses'],bdd_nodes=len(nodes),
                source_extension_clauses=extension_count,claw_centers=dict(sorted(centers.items())))

def main():
    start=time.perf_counter();calibration=B.run();catalogue=read('catalogue.json');receipt=read('result.json')
    for name,h in receipt['hashes'].items():assert sha(ROOT/name)==h,name
    tiny=read('preflight.json');tiny_checked=0
    for i,c in enumerate(tiny):
        direct=maps(c['direct']);valid=False
        for positions in itertools.permutations(range(6)):
            valid|=A.brute_error(positions,direct,4)==0;tiny_checked+=1
        assert valid==c['expected'] and (c['result']['status']=='WITNESS')==valid
        fit_check(c['result'],direct,f'tiny{i}',catalogue)
    paired=read('paired_source.json');old=json.loads((ROOT/'experiments/pair_linear_graph/source.json').read_bytes());assert paired==old
    fresh=read('fresh_source.json');generated=A.regenerate(687000,[len(m) for m in fresh['direct'][:3]])
    assert generated==(fresh['positions'],fresh['permutations'],fresh['auxiliary_permutations'],maps(fresh['full']),maps(fresh['direct']),fresh['stutter_cycle'])
    first=read('paired_fit.json');detail=fit_check(first,maps(paired['direct']),'paired',catalogue,paired['positions'])
    passed=first['status']=='WITNESS';assert receipt['paired_pass']==passed and receipt['fresh_admitted']==passed
    fresh_result=None
    if passed:fresh_result=read('fresh_fit.json');fit_check(fresh_result,maps(fresh['direct']),'fresh',catalogue,fresh['positions'])
    else:assert not (HERE/'fresh_fit.json').exists()
    gate=passed and fresh_result is not None and fresh_result['status']=='WITNESS'
    assert receipt['source_gate']==gate and receipt['target_admitted']==gate
    if gate:fit_check(read('target_fit.json'),A.actual(),'target',catalogue)
    else:assert not (HERE/'target_fit.json').exists()
    output=dict(status='PASS',seconds=time.perf_counter()-start,calibration=calibration,tiny_charts=tiny_checked,paired=detail,source_gate=gate,
                result_sha256=sha(HERE/'result.json'),audit_code_sha256=sha(HERE/'audit.py'),preflight_helper_sha256=sha(HERE/'preflight_audit.py'))
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8');print(json.dumps(output),flush=True)

if __name__=='__main__':main()
