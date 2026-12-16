import hashlib,itertools,json,re,time
from pathlib import Path
from oracle import physical_model,scan_cnf,parse_model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def stationary(rows,key,param):
    n,d,s,k=param;result=[]
    for row in rows:
        pos={c:i for i,c in enumerate(key)};word=[]
        for t,label in enumerate(row):
            h=(pos[label]+t*s)%n
            if h>=k:return None
            word.append(h);a=pos[label];b=(a+d)%n
            for c,x in list(pos.items()):
                if x==a:pos[c]=b
                elif x==b:pos[c]=a
        result.append(word)
    return result

def extension(tag,oldfolder):
    old=json.loads((oldfolder/(tag+'_schema.json')).read_bytes());z=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    for key,value in old.items():
        if key not in ['cnf_sha256','clauses']:assert z[key]==value,key
    assert z['optional_core_clauses']==old['clauses']and sha(oldfolder/(tag+'.cnf'))==old['cnf_sha256']and sha(HERE/(tag+'.cnf'))==z['cnf_sha256']
    count=0
    with (oldfolder/(tag+'.cnf')).open('rb')as a,(HERE/(tag+'.cnf')).open('rb')as b:
        next(a);header=next(b).split();assert list(map(int,header[2:]))==[z['variables'],z['clauses']]
        for line in a:assert line==next(b);count+=1
        assert count==old['clauses'];extra=0
        for group in old['cores']:
            prefix=group['prefix']
            for t in range(1,len(prefix)):
                if prefix[t]in prefix[:t]:continue
                last=group['steps'][t-1];now=group['steps'][t]
                for i,panel in enumerate(group['panels']):
                    edge=old['paths'][panel][t+1]
                    for h in range(old['parameter'][3]):
                        expected=[-last['alive'][i],-now['main'][h],-old['heads'][edge][h],now['alive'][i],0]
                        assert list(map(int,next(b).split()))==expected;extra+=1
        assert not b.read()and extra==z['maximal_added_clauses']and count+extra==z['clauses']
    return dict(tag=tag,inherited=count,added=extra,variables=z['variables'])

def native(rec):
    tag=rec['tag'];c=rec['container'];state=c['State'];host=c['HostConfig']
    assert not state['Running']and not state['OOMKilled']and not rec['external_stop']
    assert host['NanoCpus']==12*10**9 and host['Memory']==24*2**30
    assert c['Image']=='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
    assert len(c['Mounts'])==1 and c['Mounts'][0]['Destination']=='/input'and not c['Mounts'][0]['RW']
    assert all(p.suffix=='.cnf'for p in(HERE/'inputs').iterdir())
    for arg in ['-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1']:assert arg in rec['args']
    if tag in ['actual','control']:assert '-t=600'in rec['args']
    assert sha(HERE/(tag+'.log'))==rec['log_sha256']
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes());assert sha(HERE/(tag+'.cnf'))==sha(HERE/'inputs'/(tag+'.cnf'))==z['cnf_sha256']
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text());assert re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]==rec['status']
    physical=None
    if rec['status']=='SATISFIABLE':
        t=parse_model(HERE/(tag+'.log'),z['variables']);scan_cnf(HERE/(tag+'.cnf'),t);physical=physical_model(z,t)
        assert stationary(z['rows'],physical['key'],z['parameter'])==physical['inputs']and t==(HERE/(tag+'_returned.bin')).read_bytes()
        assert physical==rec['validation']['physical']
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    if tag in ['actual','control']:assert sorted(int(r[0])for r in stats)==list(range(16))and all(int(r[1])>0 for r in stats)
    return dict(tag=tag,status=rec['status'],native_seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1]),workers_with_conflicts=sum(int(r[1])>0 for r in stats)),physical

def semantics():
    from pysat.solvers import Solver
    from pysat.formula import CNF
    oldfolder=ROOT/'experiments/naugam_core_s13';pre=json.loads((HERE/'preflight.json').read_bytes());total=0;exacts=[]
    for p,v in pre['hashes'].items():assert sha(ROOT/p)==v,p
    for rec in pre['cases']:
        tag=rec['tag'];exacts.append(extension(tag,oldfolder));f=rec['fixture'];expected=[]
        for key in itertools.permutations(range(f['parameter'][0])):
            total+=1
            if stationary(f['rows'],key,f['parameter'])is not None:expected.append(list(key))
        assert expected==rec['valid_keys']
        if rec['added_clauses']:
            z=json.loads((HERE/(tag+'_schema.json')).read_bytes());found=[]
            with Solver(name='cadical195',bootstrap_with=CNF(from_file=str(HERE/(tag+'.cnf'))).clauses)as solver:
                while solver.solve():
                    model={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[model[v]for v in range(1,z['variables']+1)])
                    scan_cnf(HERE/(tag+'.cnf'),truth);found.append(physical_model(z,truth)['key'])
                    solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
            assert sorted(found)==expected
    assert total==31440 and len(pre['pure'])==512
    for row in pre['pure']:
        words=row['words'];states={(0,1,2)}
        for t,code in enumerate([10,11,10]):
            new=set()
            for previous in states:
                for head in [0,1]:
                    keep=tuple(i for i in previous if words[i][t]==head)
                    if keep and len(previous)-len(keep)<=int(t==1):new.add(keep)
            states=new
        assert bool(states)==row['maximal']
    return dict(roots=total,changed_tiny_CNF_projected_sets_reenumerated=2,pure_arrays=512,formulas=exacts)

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for p,v in r['hashes'].items():assert sha(ROOT/p)==v,p
    old=ROOT/'experiments/naugam_core_s7_revisit';source=json.loads((HERE/'source.json').read_bytes());assert sha(HERE/'source.json')==sha(old/'source.json')
    assert source['seed']==892000
    assert stationary(source['rows'],source['key'],[83,34,7,41])==source['words']
    pre=semantics();ext=extension('control',old)
    z=json.loads((HERE/'control_schema.json').read_bytes());t=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',t);phys=physical_model(z,t)
    assert phys['key']==source['key']and phys['inputs']==source['words']and sha(HERE/'control_known.bin')==sha(old/'control_known.bin')
    for rec in r['smokes']:native(rec)
    reports=[]
    for rec in r['outcomes']:
        report,phys=native(rec)
        if report['tag']=='control':
            assert report['status']!='UNSATISFIABLE'
            if phys is not None:report.update(key_equal=phys['key']==source['key'],heads_equal=phys['inputs']==source['words'])
        if report['tag']=='actual':ext_actual=extension('actual',old)
        reports.append(report)
    control=next(row for row in reports if row['tag']=='control')
    assert r['actual_run']==(control['status']=='SATISFIABLE')and len(reports)==1+int(r['actual_run'])
    paths=[HERE/name for name in ['PLAN.md','check.py','preflight.json','result.json','source.json','control_known.bin']]+list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',semantics=pre,control_extension=ext,outcomes=reports,actual_run=r['actual_run'],source_unchanged=True,seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(dict(status='PASS',outcomes=reports,seconds=audit['seconds'])))
if __name__=='__main__':main()
