"""Independent fixed-input, model, configuration and resource receipt audit."""
import hashlib,importlib.util,json,re,subprocess,tarfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];INPUT=ROOT/'experiments/naugam_kissat';OLD=ROOT/'experiments/naugam_eager_cnf'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def physical_check(rec):
    source=json.loads((OLD/'source.json').read_text());key=rec['key'];assert sorted(key)==list(range(83));assert digest(key)==rec['key_sha256']
    train=[0,1,2,6,7,8];reserve=[3,4,5];decoded=[];rename={};reverse={};consistent=True
    for panel in train:
        deck=key.copy();word=[]
        for c in source['rows'][panel]:
            index=deck.index(c);assert index<41;word.append(index);other=(index+33)%83;deck[index],deck[other]=deck[other],deck[index];deck=deck[75:]+deck[:75]
        decoded.append(word)
        for a,b in zip(source['inputs'][panel],word,strict=True):
            if a in rename and rename[a]!=b or b in reverse and reverse[b]!=a:consistent=False
            rename[a]=b;reverse[b]=a
    assert decoded==rec['decoded_training']and consistent==rec['training_alignment']
    params=json.loads((OLD/'control.json').read_text())['result']
    for a,u,b,v,n in params['words']:assert decoded[a][u+1:u+n]==decoded[b][v+1:v+n]
    if not consistent:assert not rec['passed'];return False
    recorded={int(k):v for k,v in rec['rename'].items()};assert recorded==rename and digest(rename)==rec['rename_sha256']
    forecasts=[]
    for panel in reserve:
        positions={card:pos for pos,card in enumerate(key)};out=[]
        for a in source['inputs'][panel]:
            h=rename[a];emitted=next(c for c,p in positions.items()if p==h);out.append(emitted);partner=(h+33)%83
            positions={c:((partner if p==h else h if p==partner else p)+8)%83 for c,p in positions.items()}
        forecasts.append(out)
    assert forecasts==rec['predictions']and rec['reserve_cells']==360;okay=forecasts==[source['rows'][i]for i in reserve];assert okay==rec['passed'];return okay
def main():
    start=time.monotonic();rec=json.loads((HERE/'result.json').read_text());indpath=INPUT/'check.py';ind=module('independent_clause_tools',indpath)
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    assert sha(HERE/'source.tar.gz')=='40fdadbde7f924275508949b75dc98ab9afac2e068ac2bd66a3d71b77a0e5e6e'
    assert rec['commit']=='31e6cf957cd2bb442b41f075cf2ece789f9f1d34'
    build=json.loads((HERE/'build.json').read_text());assert build['exit_code']==0
    image=json.loads((HERE/'image.json').read_text());assert rec['image']==image['Id'];versions=(HERE/'versions.txt').read_text()
    nativehash=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',rec['image'],'/opt/painless/build/release/painless_release'],text=True).split()[0];assert nativehash==versions.split()[0]
    assert '\n4.0.2\n'in versions and '12.2.0'in versions
    sourcepaths=['src/solvers/CDCL/Kissat.cpp','solvers/kissat/src/painless.c','src/sharing/LocalStrategies/HordeSatSharing.cpp','src/working/PortfolioSimple.cpp']
    actual=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',rec['image']]+['/opt/painless/'+p for p in sourcepaths],text=True).splitlines()
    with tarfile.open(HERE/'source.tar.gz')as tar:
        for path,line in zip(sourcepaths,actual,strict=True):
            name=next(n for n in tar.getnames()if n.endswith('/'+path));assert hashlib.sha256(tar.extractfile(name).read()).hexdigest()==line.split()[0]
    adapters=json.loads((INPUT/'adapters.json').read_text())
    for row in adapters:
        path=INPUT/'inputs'/(row['tag']+'.cnf');assert sha(path)==row['file_sha256'];payload=hashlib.sha256()
        with path.open('rb')as stream:
            assert stream.readline().decode().strip()==row['header']
            for block in iter(lambda:stream.read(1048576),b''):payload.update(block)
        assert payload.hexdigest()==row['payload_sha256']==sha(OLD/(row['tag']+'.cnf'))
    assert adapters[-1]['payload_sha256']=='fb91ae919f40cfdedb874e084c51aae7b226c5e039ac04e21ad37892eef943f0'
    prior=json.loads((OLD/'audit.json').read_text());assert prior['status']=='PASS'and prior['control']['model_sha256']==adapters[-1]['payload_sha256']
    clauses=0
    for fixture in rec['preflight']:
        assert fixture['status']==('UNSATISFIABLE'if fixture['tag']=='unsat'else'SATISFIABLE')
        assert fixture['exit_code']==(20 if fixture['tag']=='unsat'else 10)
        assert not fixture['external_stop']and not fixture['container']['State']['Running']and not fixture['container']['State']['OOMKilled']
        assert sha(HERE/(fixture['tag']+'.log'))==fixture['log_sha256']
        if fixture['status']=='SATISFIABLE':
            path=INPUT/'sat.cnf'if fixture['tag']=='sat'else OLD/(fixture['tag']+'.cnf');truth=ind.literals(HERE/(fixture['tag']+'.log'));maximum,count=ind.check_clauses(path,truth);assert fixture['literal_check']==dict(variables=len(truth),clauses_checked=count);clauses+=count
    assert len(rec['preflight'])==14 and clauses==6520
    native=rec['control'];assert native==json.loads((HERE/'control.json').read_text());assert sha(HERE/'control.log')==native['log_sha256']
    for flag in ['-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1','-v=1','-t=600']:assert flag in native['args']
    assert rec['image']in native['args'];assert native['container']['Config']['Image']==rec['image']
    state=native['container']['State'];assert not state['Running'];host=native['container']['HostConfig'];assert host['NanoCpus']==16000000000 and host['Memory']==64*1024**3
    text=re.sub(r'\x1b\[[0-9;]*m','',(HERE/'control.log').read_text());assert 'Producers: 16, Consumers: 16'in text and 'All solvers are fully initialized and launched'in text
    launches=re.findall(r'c\[([0-9.]+)\] All solvers are fully initialized and launched',text);sharers=re.findall(r'c\[([0-9.]+)\] Sharer 0 will start now',text)
    sharing=re.findall(r'Strategy Basic Stats: receivedCls (\d+), sharedCls (\d+), filteredAtImport: (\d+)',text)
    rows=re.findall(r'^c\| K(\d+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|',text,re.M)
    # The C adapter assigns raw counters to misleadingly named *PerSec/*PerConf
    # fields. Validate the executed adapter source above and report actual totals.
    stats=[dict(worker=int(i),conflicts=int(c),propagations=int(p),restarts=int(r),decisions=int(d))for i,c,p,r,d in rows]
    if native['status']in ['UNKNOWN','SATISFIABLE']and not native['external_stop']and not state['OOMKilled']:
        assert len(stats)==16 and {r['worker']for r in stats}==set(range(16));assert sharing
        assert launches and sharers and all(r['conflicts']>0 and r['decisions']>0 for r in stats)
    cpus=[];thread_counts=[]
    for sample in native['resources']:
        if sample['stats']:cpus.append(float(json.loads(sample['stats'])['CPUPerc'].rstrip('%')))
        for line in sample['top'].splitlines()[1:]:thread_counts.append(int(line.split()[-1]))
    assert max(cpus)>800 and max(thread_counts)>=18
    gate=False
    if native['status']=='SATISFIABLE':
        truth=ind.literals(HERE/'control.log');_,count=ind.check_clauses(OLD/'control.cnf',truth);assert count==12408575;gate=physical_check(rec['physical_gate'])
    else:assert not rec['physical_gate']['passed']and not re.search(r'^v ',text,re.M)
    assert rec['actual']=='UNRUN'
    totals={key:sum(row[key]for row in stats)for key in ['conflicts','propagations','restarts','decisions']}
    audit=dict(status='PASS',preflight_formulas=14,preflight_clauses_checked=clauses,native_status=native['status'],exit_code=native['exit_code'],external_stop=native['external_stop'],oom=state['OOMKilled'],workers=stats,worker_totals=totals,worker_launch_seconds=list(map(float,launches)),sharer_launch_seconds=list(map(float,sharers)),sharing_stats=[dict(received=int(a),broadcast_selections=int(b),filtered_at_import=int(c))for a,b,c in sharing],max_sampled_cpu_percent=max(cpus),max_sampled_os_threads=max(thread_counts),physical_gate_passed=gate,known_sat_certificate_reused=prior['control'],seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'Dockerfile',HERE/'run.py',HERE/'check.py',HERE/'result.json',HERE/'control.log',HERE/'versions.txt',HERE/'image.json',HERE/'source.tar.gz',OLD/'audit.json',indpath,ROOT/'data/corpus.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
