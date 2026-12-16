import itertools,json,time
from encode import HERE,ROOT,sha,digest
from oracle import physical_model,scan_cnf
import maximal_check,prior_check
from source_check import regenerate
from native_check import native

def independent_rules(rows,param):
    n,d,s,k=param
    if s<1 or d+s<k or d+s>n-k:return dict(limit=0,stars=[],partners=[])
    limit=0
    while k-1+d+(limit+1)*s<n:limit+=1
    stars=[];forbidden=set()
    for t in range(1,limit+1):
        groups={}
        for i,row in enumerate(rows):
            if len(row)>t:groups.setdefault(tuple(row[1:t+1]),[]).append(i)
        components=[]
        for group in groups.values():
            unseen=set(group)
            while unseen:
                start=min(unseen);todo=[start];component=set()
                while todo:
                    i=todo.pop()
                    if i in component:continue
                    component.add(i);todo.extend(j for j in group if j not in component and rows[i][0]!=rows[j][0])
                unseen-=component
                if len(component)>1:components.append(sorted(component))
        for group in sorted(components):
            stars.extend([group[0],i,t]for i in group[1:])
            if d:
                for i in group:forbidden.add((i,rows[i][t]))
    return dict(limit=limit,stars=stars,partners=[list(r)for r in sorted(forbidden)])

def exact(tag):
    base=maximal_check.exact(tag);z=json.loads((HERE/(tag+'_schema.json')).read_bytes());rules=independent_rules(z['rows'],z['parameter']);assert rules==z['horizon_rules']
    n,d,s,k=z['parameter'];extra=0
    with (HERE/(tag+'.cnf')).open('rb')as stream:
        next(stream)
        for _ in range(z['horizon_base_clauses']):assert stream.readline()
        def clause(lits):
            nonlocal extra
            assert list(map(int,stream.readline().split()))==list(lits)+[0];extra+=1
        for a,b,t in rules['stars']:
            left=z['heads'][z['paths'][a][t]];right=z['heads'][z['paths'][b][t]]
            for h in range(k):clause([-left[h],right[h]]);clause([left[h],-right[h]])
        for panel,code in rules['partners']:
            head=z['heads'][z['paths'][panel][0]]
            for h in range(k):
                assert h+d<n
                clause([-head[h]]+[v if not(code&(1<<i))else-v for i,v in enumerate(z['root'][h+d])])
        assert not stream.read()and extra==z['horizon_added_clauses']and z['clauses']==base['clauses']+extra
    return dict(tag=tag,variables=z['variables'],base_clauses=base['clauses'],added_clauses=extra,clauses=z['clauses'],horizon_stars=len(rules['stars']),partner_exclusions=len(rules['partners']))

def small():
    from pysat.solvers import Solver
    from pysat.formula import CNF
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for p,v in pre['hashes'].items():assert sha(ROOT/p)==v,p
    count=0;formulas=[]
    for rec in pre['cases']:
        tag=rec['tag'];f=rec['fixture'];expected=[]
        for key in itertools.permutations(range(f['parameter'][0])):
            count+=1
            if prior_check.stationary(f['rows'],key,f['parameter'])is not None:expected.append(list(key))
        assert expected==rec['valid_keys'];formulas.append(exact(tag));found=[];z=json.loads((HERE/(tag+'_schema.json')).read_bytes())
        old=ROOT/rec['old_folder'];original=json.loads((old/(tag+'_schema.json')).read_bytes())
        with (old/(tag+'.cnf')).open('rb')as a,(HERE/(tag+'.cnf')).open('rb')as b:
            next(a);next(b)
            for line in a:assert line==next(b)
        assert original['clauses']==z['horizon_base_clauses']and original['variables']==z['variables']
        with Solver(name='cadical195',bootstrap_with=CNF(from_file=str(HERE/(tag+'.cnf'))).clauses)as solver:
            while solver.solve():
                model={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[model[v]for v in range(1,z['variables']+1)])
                scan_cnf(HERE/(tag+'.cnf'),truth);found.append(physical_model(z,truth)['key']);solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
    assert count==757200
    witnesses=json.loads((ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json').read_bytes())['witnesses']
    outliers=0
    for rec in witnesses:
        from oracle import encrypt
        words=[w[:3]for w in rec['words']];rows=encrypt(words,rec['key'],rec['parameter']);r=independent_rules(rows,rec['parameter']);assert r['limit']==1
        for a,b,t in r['stars']:assert words[a][t]==words[b][t]
        for panel,c in r['partners']:assert rec['key'][(words[panel][0]+rec['parameter'][1])%83]!=c
        outliers+=len({w[2]for w in words})>1
    assert outliers==9
    return dict(status='PASS',root_permutations=count,formula_projection_checks=formulas,old83_outliers_preserved=outliers)

def inventory():
    path=ROOT/'experiments/naugam_window37/scope_inventory.json';data=json.loads(path.read_bytes());cases=data['ordered_survivors']
    assert cases[0]==dict(d=36,s=1,k=37,status='open')and cases[1]==dict(d=35,s=2,k=37,status='open')
    scope=json.loads((ROOT/'experiments/naugam_window37/scope_result.json').read_bytes());assert scope['actual_status']=='UNSATISFIABLE'
    return cases

def source_certificate():
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    source=json.loads((HERE/'source.json').read_bytes());key,words,construction=regenerate(actual,[83,35,2,37],896000)
    assert source['parameter']==[83,35,2,37]and source['seed']==896000 and key==source['key']and words==source['words']and construction==source['construction']
    assert prior_check.stationary(source['rows'],key,source['parameter'])==words
    assert {c for row in source['rows']for c in row}==set(range(83))and all(row[:6]==target[:6]for row,target in zip(source['rows'],actual))
    z=json.loads((HERE/'control_schema.json').read_bytes());assert z['rows']==source['rows']and sum(map(len,z['rows']))==1036 and len(z['states'])==1037
    assert z['horizon_rules']==independent_rules(actual,[83,35,2,37])and len(z['horizon_rules']['stars'])==37 and len(z['horizon_rules']['partners'])==45
    assert z['horizon_added_clauses']==4403
    t=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',t);phys=physical_model(z,t);assert phys['key']==key and phys['inputs']==words
    return dict(key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(source['rows']),known_states=1037,added_clauses=4403)

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());assert result['status']=='TERMINAL'
    for p,v in result['hashes'].items():assert sha(ROOT/p)==v,p
    assert result['parameter']==[83,35,2,37];inventory();pre=small();source=source_certificate();formulas=[exact('control')]
    for rec in result['smokes']:native(rec)
    source_data=json.loads((HERE/'source.json').read_bytes());reports=[];gate=False
    for rec in result['outcomes']:
        report,phys=native(rec)
        if report['tag']=='control':
            assert report['status']!='UNSATISFIABLE'
            if phys is not None:
                report.update(key_equal=phys['key']==source_data['key'],heads_equal=phys['inputs']==source_data['words']);gate=report['key_equal']and report['heads_equal']
        elif report['tag']=='actual':
            assert gate;formulas.append(exact('actual'));raw=json.loads((ROOT/'data/corpus.json').read_bytes());z=json.loads((HERE/'actual_schema.json').read_bytes())
            assert z['rows']==[raw['full'][n]for n in raw['names']]and sum(map(len,z['rows']))==1036
        reports.append(report)
    assert result['strict_gate']==gate and result['actual_run']==gate and len(reports)==1+int(gate)
    paths=[HERE/name for name in ['PLAN.md','check.py','preflight.json','result.json','source.json','control_known.bin','before_native.json','manifest.json','setup_correction.json']]+list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',parameter=[83,35,2,37],small=pre,source_certificate=source,formulas=formulas,outcomes=reports,strict_gate=gate,actual_run=gate,
        seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(dict(status='PASS',outcomes=reports,seconds=audit['seconds'])))
if __name__=='__main__':main()
