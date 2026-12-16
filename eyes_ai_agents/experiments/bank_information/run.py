"""Paired oracle-information diagnostic; workers receive only declared fields."""
import concurrent.futures
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import ortools
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';OLDPATH=ROOT/'experiments/repeat_bank_sat/model.py';PRIOR=ROOT/'experiments/repeat_bank_sat/results'
spec=importlib.util.spec_from_file_location('n105_repeat_kernel',OLDPATH);OLD=importlib.util.module_from_spec(spec);spec.loader.exec_module(OLD)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def validate(data):
    fields={'n','cap','H','label_order','rows','seed','wall','arm'}
    if data['arm'] in ['D','DP']:fields.add('left_count')
    if data['arm'] in ['P','DP']:fields.add('palette')
    assert data['arm'] in ['D','P','DP'] and set(data)==fields
    n=data['n'];assert len(data['label_order'])==n-1 and set(data['label_order'])==set(range(n))-{data['H']}
    if 'left_count' in data:assert 0<=data['left_count']<n
    if 'palette' in data:assert data['palette']==sorted(set(data['palette'])) and len(data['palette'])<=data['cap'] and all(0<abs(v)<n for v in data['palette'])
def build(data,blocked=None):
    validate(data);n=data['n']
    if data['arm']=='D':m,bank,use,events,unique=OLD.build(data)
    else:
        events=OLD.events(data['rows'],n,data['H'],data['label_order']);unique=sorted({(v['token'],tuple(v['between'])) for v in events});m=cp_model.CpModel();bank=[m.new_bool_var(f'b{i}') for i in range(n-1)];m.add(bank[0]==0);use=None;domain=cp_model.Domain.from_values(data['palette'])
        for token,between in unique:m.add_linear_expression_in_domain(1+len(between)-sum(bank[v] for v in between)-(len(between)+2)*bank[token],domain)
    if 'left_count' in data:m.add(sum(bank)==data['left_count'])
    if blocked is not None:
        assert len(blocked)==n-1 and set(blocked)<={0,1};m.add_bool_or([b.Not() if v else b for b,v in zip(bank,blocked)])
    error=m.validate();assert not error,error
    return m,bank,use,events,unique
def solve(data,blocked=None,wall=None):
    m,bank,use,events,unique=build(data,blocked);proto=m.proto.SerializeToString() if hasattr(m.proto,'SerializeToString') else str(m.proto).encode();s=cp_model.CpSolver();s.parameters.max_time_in_seconds=data['wall'] if wall is None else wall;s.parameters.max_deterministic_time=float('inf');s.parameters.num_search_workers=1;s.parameters.random_seed=data['seed'];status=s.solve(m);witness=None
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        bits=[int(s.value(v)) for v in bank];ranks=[OLD.decode(bits,e) for e in events];support=sorted(set(ranks));assert len(support)<=data['cap']
        if blocked is not None:assert bits!=blocked
        witness=dict(bank=bits,bank_sha256=digest(bits),prefix_ranks=ranks,prefix_support=support,enabled_ranks=([i-(data['n']-1) for i,v in enumerate(use) if s.value(v)] if use is not None else data['palette']))
    return dict(status=s.status_name(status),witness=witness,wall=s.wall_time,deterministic=s.response_proto.deterministic_time,branches=s.num_branches,conflicts=s.num_conflicts,source_variables=len(m.proto.variables),source_constraints=len(m.proto.constraints),unique_events=len(unique),proto_sha256=hashlib.sha256(proto).hexdigest(),native_parameters=str(s.parameters),response_stats=s.response_stats(),blocked_sha256=digest(blocked) if blocked is not None else None)
def worker(path):
    data=read(path);validate(data);assert data['n']==83 and data['cap']==26 and data['wall']==60 and len(data['rows'])==9 and sum(map(len,data['rows']))==946
    def event(stage):
        with (path.parent/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(stage=stage,time=time.monotonic()))+'\n')
    event('PRIMARY_ENTER');primary=solve(data);event('PRIMARY_EXIT');print(json.dumps(dict(primary_frozen=primary),separators=(',',':')),flush=True);alternative=None
    if primary['witness']:
        event('ALTERNATIVE_ENTER');alternative=solve(data,primary['witness']['bank'],10);event('ALTERNATIVE_EXIT')
    result=dict(primary=primary,alternative=alternative,input_sha256=sha(path),script_sha256=sha(__file__),kernel_sha256=sha(OLDPATH),tokens_sha256=sha(ROOT/'experiments/bank_tokens/tokens.py'),runtime=dict(python=platform.python_version(),ortools=ortools.__version__))
    print(json.dumps(result,separators=(',',':')),flush=True)
def oracle_values(source,base):
    left=set(source['deck'][:source['k']]);bits=[int(v in left) for v in base['label_order']];sign=-1 if bits[0] else 1
    if sign==-1:bits=[1-v for v in bits]
    events=OLD.events(base['rows'],83,base['H'],base['label_order']);palette=sorted({sign*(source['selectors'][e['row']][e['pos']]-source['k']) for e in events})
    assert len(palette)<=26;return dict(left_count=sum(bits),palette=palette,gauge=sign)
def evaluate(result,data,source):
    if not result['witness']:return dict(gate=False,reason='NO_BANK_WITNESS')
    bits=result['witness']['bank'];records=OLD.events(source['rows'],83,data['H'],data['label_order']);prefix=[e for e in records if e['pos']<len(source['rows'][e['row']])-10];suffix=[e for e in records if e['pos']>=len(source['rows'][e['row']])-10]
    def z(e):return OLD.decode(bits,e)
    def right(part,sign):return sum(sign*z(e)==source['selectors'][e['row']][e['pos']]-source['k'] for e in part)
    sign=max([1,-1],key=lambda s:right(prefix,s));a=right(prefix,sign);b=right(suffix,sign);support=set(z(e) for e in prefix);inside=sum(z(e) in support for e in suffix);left=set(source['deck'][:source['k']]);agree=sum((v if sign==1 else 1-v)==int(c in left) for v,c in zip(bits,data['label_order']))
    return dict(gate=a>=.95*len(prefix) and b>=.9*len(suffix) and inside>=.9*len(suffix),prefix_correct=a,prefix_total=len(prefix),suffix_correct=b,suffix_total=len(suffix),suffix_support=inside,bank_agreement=agree,bank_total=82,reflection=sign,first_events_forecast=False)
def preflight():
    cases=read(PRIOR/'preflight.json')['cases'];records=[]
    for i,case in enumerate(cases):
        base=case['input'];events=OLD.events(base['rows'],5,base['H'],base['label_order']);anchor=case['oracle_solutions'][0] if case['oracle_solutions'] else [0]*4;count=sum(anchor);palette=sorted({OLD.decode(anchor,e) for e in events})[:base['cap']]
        if i%2:count=(count+1)%5;palette=[1]
        for arm in ['D','P','DP']:
            data=dict(base,arm=arm)
            if arm in ['D','DP']:data['left_count']=count
            if arm in ['P','DP']:data['palette']=palette
            expected=[b for b in case['oracle_solutions'] if ('left_count' not in data or sum(b)==data['left_count']) and ('palette' not in data or all(OLD.decode(b,e) in data['palette'] for e in events))];r=solve(data);assert r['status'] in ['OPTIMAL','FEASIBLE','INFEASIBLE'] and bool(r['witness'])==bool(expected);alternative=None
            if r['witness']:
                assert r['witness']['bank'] in expected;alternative=solve(data,r['witness']['bank'],7);assert alternative['status'] in ['OPTIMAL','FEASIBLE','INFEASIBLE'];assert bool(alternative['witness'])==any(b!=r['witness']['bank'] for b in expected)
                if alternative['witness']:assert alternative['witness']['bank'] in expected
            records.append(dict(fixture=i,arm=arm,input=data,expected=expected,result=r,alternative=alternative))
    save(OUT/'preflight.json',dict(status='PASS',cases=records,N104_preflight_sha256=sha(PRIOR/'preflight.json'),script_sha256=sha(__file__),kernel_sha256=sha(OLDPATH)));print('N105 preflight PASS192 oracle-conditioned tiny cases and alternatives.',flush=True)
def execute(name):
    folder=OUT/name;start=time.monotonic();env=os.environ.copy()
    for field in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:env[field]='1'
    p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'run.py'),'--worker',str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',env=env);save(folder/'live_process.json',dict(pid=p.pid,parent_pid=os.getpid(),start=start,parent_deadline=100));killed=False;kill=None
    try:stdout,stderr=p.communicate(timeout=100)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;k=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=k.returncode,stdout=k.stdout,stderr=k.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');result=None
    if p.returncode==0 and not killed:
        lines=stdout.splitlines();assert len(lines)==2;result=json.loads(lines[1]);assert json.loads(lines[0])['primary_frozen']==result['primary']
    source=read(PRIOR/name.split('/')[1]/'source.json');data=read(folder/'input.json');record=dict(case=name,result=result,evaluation=evaluate(result['primary'],data,source) if result else dict(gate=False,reason='PROCESS_FAILURE'),alternative_evaluation=evaluate(result['alternative'],data,source) if result and result['alternative'] else None,exitcode=p.returncode,reaped=p.poll() is not None,kill_requested=killed,kill_record=kill,elapsed_seconds=time.monotonic()-start,parent_deadline=100,hashes={f:sha(folder/f) for f in ['input.json','stdout.txt','stderr.txt','live_process.json','events.jsonl'] if (folder/f).exists()});save(folder/'result.json',record)
    print(name,'done',result['primary']['status'] if result else 'PROCESS_FAILURE','gate',record['evaluation']['gate'],'alternative',result['alternative']['status'] if result and result['alternative'] else None,flush=True);return record
def main():
    OUT.mkdir();priorindex=read(PRIOR/'index.json');assert not priorindex['first_stage_passed'];assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';jobs=[];sources={};originals={};gifts={}
    for arm in ['D','P','DP']:(OUT/arm).mkdir()
    for i in range(4):
        for kind in ['original','conjugate']:
            name=f'plant{i}_{kind}';source=read(PRIOR/name/'source.json');base=read(PRIOR/name/'input.json');oracle=oracle_values(source,base);sources[name]=sha(PRIOR/name/'source.json');originals[name]=sha(PRIOR/name/'input.json');gifts[name]=oracle
            for arm in ['D','P','DP']:
                full=arm+'/'+name;folder=OUT/full;folder.mkdir();data=dict(base,wall=60,arm=arm)
                if arm in ['D','DP']:data['left_count']=oracle['left_count']
                if arm in ['P','DP']:data['palette']=oracle['palette']
                save(folder/'input.json',data);jobs.append(full)
    save(OUT/'preparation.json',dict(experiment='N105',source_sha256=sources,original_input_sha256=originals,oracle_values=gifts,jobs=jobs,N104_index_sha256=sha(PRIOR/'index.json'),N104_audit_sha256=sha(PRIOR/'audit.json'),corpus_sha256=sha(ROOT/'data/corpus.json'),protocol_sha256=sha(HERE/'PROTOCOL.md'),script_sha256=sha(__file__),kernel_sha256=sha(OLDPATH)))
    preflight();negative=OUT/'negatives';negative.mkdir();negatives=[]
    for kind in ['bank','suffix']:
        folder=negative/kind;folder.mkdir();data=read(OUT/'P/plant0_original/input.json')
        if kind=='bank':data['known_bank']=[0]*82
        else:data['rows'][0].append(0)
        save(folder/'input.json',data);r=subprocess.run([sys.executable,'-X','utf8','-B',str(HERE/'run.py'),'--worker',str(folder/'input.json')],capture_output=True,text=True,encoding='utf-8',timeout=30);assert r.returncode!=0 and not r.stdout.strip() and not (folder/'events.jsonl').exists();(folder/'stderr.txt').write_text(r.stderr,encoding='utf-8');negatives.append(dict(kind=kind,exitcode=r.returncode,input_sha256=sha(folder/'input.json'),stderr_sha256=sha(folder/'stderr.txt')))
    save(OUT/'bindings.json',dict(preparation_sha256=sha(OUT/'preparation.json'),preflight_sha256=sha(OUT/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','run.py']},inputs={name:sha(OUT/name/'input.json') for name in jobs},negatives=negatives))
    first=[name for name in jobs if 'plant0_' in name]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(execute,first))
    continuing=any(r['result'] and r['result']['primary']['witness'] for r in results)
    if continuing:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results+=list(pool.map(execute,[name for name in jobs if name not in first]))
    save(OUT/'index.json',dict(experiment='N105',bindings_sha256=sha(OUT/'bindings.json'),performed=[r['case'] for r in results],unrun=[name for name in jobs if name not in [r['case'] for r in results]],continued_after_first=continuing,result_hashes={r['case']:sha(OUT/r['case']/'result.json') for r in results},privileged_oracle_diagnostic=True,actual_fits=0,blind_recovery_claim=False,solution_claim=False));print('N105 terminal',len(results),'fits; oracle diagnostic only.',flush=True)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker':worker(Path(sys.argv[2]))
    else:main()
