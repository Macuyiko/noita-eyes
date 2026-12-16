"""Core-guided rank-support calibration with owned process deadlines."""
import concurrent.futures
import gzip
import hashlib
import inspect
import itertools
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import pysat
from pysat.examples.rc2 import RC2
from pysat.solvers import Minisat22
import model as M
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N107|20261103|'+s).encode()).digest()[:8],'big')
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def pack(p,x):p.write_bytes(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def candidate(j,lengths):
    s=seed(f'candidate|{j}');rng=random.Random(s);deck=list(range(83));rng.shuffle(deck);k=rng.randrange(20,42);S=sorted([0,82]+rng.sample([v for v in range(1,82) if v!=k],24));rows=[];words=[]
    for length in lengths:
        d=list(deck);row=[];word=[]
        for _ in range(length):p=rng.choice(S);c=d.pop(p);d.insert(k,c);row.append(c);word.append(p)
        rows.append(row);words.append(word)
    return dict(candidate=j,generation_seed=s,deck=deck,k=k,S=S,H=deck[k],rows=rows,selectors=words,key_sha256=digest(dict(deck=deck,k=k,S=S)))
def prepare():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';lengths=[len(read(corpus)['full'][n]) for n in NAMES];assert sum(lengths)==1036;allsource=[candidate(j,lengths) for j in range(64)];eligibility=[]
    for s in allsource:
        coverage=len({v for row in s['rows'] for v in row[:-10]});eligibility.append(dict(candidate=s['candidate'],generation_seed=s['generation_seed'],key_sha256=s['key_sha256'],rows_sha256=digest(s['rows']),coverage=coverage,eligible=coverage==83))
    selected=[s for s,e in zip(allsource,eligibility) if e['eligible']][:4];jobs=[];assert len(selected)==4
    for i,s in enumerate(selected):
        mapping=list(range(83));random.Random(seed(f'rename|{i}')).shuffle(mapping)
        for kind in ['original','conjugate']:
            source=dict(s);order=[v for v in range(83) if v!=s['H']]
            if kind=='conjugate':source.update(deck=[mapping[v] for v in s['deck']],H=mapping[s['H']],rows=[[mapping[v] for v in row] for row in s['rows']]);source['key_sha256']=digest(dict(deck=source['deck'],k=source['k'],S=source['S']));order=[mapping[v] for v in order]
            source.update(kind=kind,selected_index=i,renaming=mapping if kind=='conjugate' else list(range(83)));name=f'plant{i}_{kind}';folder=OUT/name;folder.mkdir();save(folder/'source.json',source);save(folder/'input.json',dict(n=83,cap=26,H=source['H'],label_order=order,rows=[r[:-10] for r in source['rows']],wall=180));jobs.append(name)
    save(OUT/'preparation.json',dict(experiment='N107',corpus_sha256=sha(corpus),lengths=lengths,eligibility=eligibility,selected=[s['candidate'] for s in selected],jobs=jobs));return jobs
def literal_value(lit,truth):return (abs(lit) in truth)==(lit>0)
def preflight(jobs):
    circuits={};countercases=[];rng=random.Random(10720261103)
    tests=[(d,b) for d in range(9) for b in range(1<<d)]+[(d:=rng.randrange(9,83),rng.getrandbits(d)) for _ in range(64)]
    for degree in sorted({d for d,b in tests}):
        c=M.Circuit();inputs=[c.new() for _ in range(degree)];out,ci=c.counter(inputs);circuits[str(degree)]=dict(hard=c.hard,inputs=inputs,output=out,meta=dict(nv=c.nv,gates=c.gates,cells=c.cells,adders=c.adders,counters=c.counters))
    for degree,bank in tests:
        c=circuits[str(degree)];assumptions=[v if bank>>i&1 else -v for i,v in enumerate(c['inputs'])]
        with Minisat22(bootstrap_with=c['hard']) as solver:
            assert solver.solve(assumptions=assumptions);assignment=solver.get_model();truth=set(v for v in assignment if v>0);value=sum(int(literal_value(v,truth))<<i for i,v in enumerate(c['output']));assert value==bank.bit_count()
            for i,lit in enumerate(c['output']):assert not solver.solve(assumptions=assumptions+([-lit] if value>>i&1 else [lit]))
        countercases.append(dict(degree=degree,input_bank=str(bank),assignment=assignment,expected_count=value,wrong_output_rejections=len(c['output'])))
    tiny_path=ROOT/'experiments/repeat_bank_sat/results/preflight.json';tiny=read(tiny_path)['cases'];tinyresults=[]
    for i,case in enumerate(tiny):
        hard,soft,meta=M.build(case['input']);r=M.solve(hard,soft,7);assert r['status']=='NATIVE_OPTIMUM' and r['native_cost']==case['oracle_best'];w=M.bank_result(r,meta);tinyresults.append(dict(fixture=i,hard=hard,soft=soft,meta=meta,result=r,witness=w))
    fixed=[];folder=OUT/'fixed_truth';folder.mkdir()
    for name in [n for n in jobs if n.endswith('original')]:
        f=folder/name;f.mkdir();data=read(OUT/name/'input.json');source=read(OUT/name/'source.json');hard,soft,meta=M.build(data);left=set(source['deck'][:source['k']]);bits=[int(v in left) for v in data['label_order']]
        if bits[0]:bits=[1-v for v in bits]
        with Minisat22(bootstrap_with=hard) as solver:assert solver.solve(assumptions=[v if b else -v for v,b in zip(meta['bank'],bits)]);assignment=solver.get_model()
        pack(f/'formula.json.gz',dict(hard=hard,soft=soft,meta=meta));pack(f/'assignment.json.gz',assignment);fixed.append(dict(case=name,bank=bits,formula_sha256=sha(f/'formula.json.gz'),assignment_sha256=sha(f/'assignment.json.gz')))
    # Pigeonhole20into19: known UNSAT by counting; this tests interrupt handling,
    # not the solver's ability to prove that UNSAT before the deadline.
    variable=lambda p,h:1+p*19+h;php=[[variable(p,h) for h in range(19)] for p in range(20)]
    php+=[[-variable(p,h),-variable(q,h)] for h in range(19) for p in range(20) for q in range(p+1,20)];deadline=M.solve(php,[],.02);assert deadline['interrupted'] and deadline['status']=='UNKNOWN_INTERRUPTED' and deadline['assignment'] is None
    pack(OUT/'preflight_data.json.gz',dict(counter_circuits=circuits,counter_cases=countercases,tiny=tinyresults,deadline_php=php,deadline_result=deadline));save(OUT/'preflight.json',dict(status='PASS',counter_cases=len(countercases),tiny_optima=len(tinyresults),N104_tiny_sha256=sha(tiny_path),data_sha256=sha(OUT/'preflight_data.json.gz'),fixed=fixed,code={f:sha(HERE/f) for f in ['PROTOCOL.md','model.py','run.py']},events_kernel_sha256=sha(ROOT/'experiments/low_rank_banks/core.py')));print('N107 preflight PASS575popcounts/64tinyoptima/4fixedtruth/actual native interrupt.',flush=True)
def worker(path):
    data=read(path);assert set(data)=={'n','cap','H','label_order','rows','wall'} and data['n']==83 and data['cap']==26 and data['wall']==180 and len(data['rows'])==9 and sum(map(len,data['rows']))==946
    def event(stage):
        with (path.parent/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(stage=stage,time=time.monotonic()))+'\n')
    event('BUILD_ENTER');hard,soft,meta=M.build(data);pack(path.parent/'formula.json.gz',dict(hard=hard,soft=soft,meta=meta));event('COMPUTE_ENTER');solved=M.solve(hard,soft,180);event('COMPUTE_EXIT');witness=M.bank_result(solved,meta);assignment=solved.pop('assignment');pack(path.parent/'assignment.json.gz',assignment)
    result=dict(solve=solved,witness=witness,formula_sha256=sha(path.parent/'formula.json.gz'),assignment_sha256=sha(path.parent/'assignment.json.gz'),formula_variables=meta['nv'],hard_clauses=len(hard),soft_clauses=len(soft),input_sha256=sha(path),code={f:sha(HERE/f) for f in ['model.py','run.py']},events_kernel_sha256=sha(ROOT/'experiments/low_rank_banks/core.py'),runtime=dict(pysat=pysat.__version__,rc2_source_sha256=sha(inspect.getfile(RC2))))
    print(json.dumps(result,separators=(',',':')),flush=True)
def evaluate(result,source,data):
    if not result or not result['witness']:return dict(gate=False,reason='NO_BANK_WITNESS')
    bits=result['witness']['bank'];bank=sum(v<<i for i,v in enumerate(bits));records,_=M.E.events(source['rows'],83,data['H'],data['label_order']);prefix=[e for e in records if e[4]<len(source['rows'][e[3]])-10];suffix=[e for e in records if e[4]>=len(source['rows'][e[3]])-10]
    def correct(part,sign):return sum(sign*M.E.rank(bank,e)==source['selectors'][e[3]][e[4]]-source['k'] for e in part)
    sign=max([1,-1],key=lambda s:correct(prefix,s));a=correct(prefix,sign);b=correct(suffix,sign);support={M.E.rank(bank,e) for e in prefix};inside=sum(M.E.rank(bank,e) in support for e in suffix);left=set(source['deck'][:source['k']]);agreement=sum((v if sign==1 else 1-v)==int(c in left) for v,c in zip(bits,data['label_order']))
    return dict(gate=len(support)<=26 and a>=.95*len(prefix) and b>=.9*len(suffix) and inside>=.9*len(suffix),prefix_correct=a,prefix_total=len(prefix),suffix_correct=b,suffix_total=len(suffix),suffix_support=inside,bank_agreement=agreement,bank_total=82,reflection=sign,rank_support=len(support),first_events_forecast=False)
def execute(name):
    folder=OUT/name;start=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'run.py'),'--worker',str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8');save(folder/'live_process.json',dict(pid=p.pid,parent_pid=os.getpid(),start=start,parent_deadline=240));killed=False;kill=None
    try:stdout,stderr=p.communicate(timeout=240)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;k=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=k.returncode,stdout=k.stdout,stderr=k.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');result=json.loads(stdout) if p.returncode==0 and not killed else None;e=evaluate(result,read(folder/'source.json'),read(folder/'input.json'));r=dict(case=name,result=result,evaluation=e,exitcode=p.returncode,reaped=p.poll() is not None,kill_requested=killed,kill_record=kill,elapsed_seconds=time.monotonic()-start,parent_deadline=240,hashes={f:sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl','formula.json.gz','assignment.json.gz'] if (folder/f).exists()});save(folder/'result.json',r);print(name,'done',result['solve']['status'] if result else 'PROCESS_FAILURE','gate',e['gate'],'nativecost',result['solve']['native_cost'] if result else None,flush=True);return r
def main():
    OUT.mkdir();jobs=prepare();preflight(jobs);negative=OUT/'negatives';negative.mkdir();negatives=[]
    for kind in ['bank','suffix']:
        folder=negative/kind;folder.mkdir();data=read(OUT/'plant0_original/input.json')
        if kind=='bank':data['known_bank']=[0]*82
        else:data['rows'][0].append(0)
        save(folder/'input.json',data);r=subprocess.run([sys.executable,'-X','utf8','-B',str(HERE/'run.py'),'--worker',str(folder/'input.json')],capture_output=True,text=True,encoding='utf-8',timeout=30);assert r.returncode!=0 and not r.stdout.strip() and not (folder/'events.jsonl').exists();(folder/'stderr.txt').write_text(r.stderr,encoding='utf-8');negatives.append(dict(kind=kind,exitcode=r.returncode,input_sha256=sha(folder/'input.json'),stderr_sha256=sha(folder/'stderr.txt')))
    save(OUT/'bindings.json',dict(preparation_sha256=sha(OUT/'preparation.json'),preflight_sha256=sha(OUT/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','model.py','run.py']},inputs={n:sha(OUT/n/'input.json') for n in jobs},sources={n:sha(OUT/n/'source.json') for n in jobs},negatives=negatives))
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(execute,jobs[:2]))
    admitted=all(r['evaluation']['gate'] for r in results)
    if admitted:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results+=list(pool.map(execute,jobs[2:]))
    save(OUT/'index.json',dict(experiment='N107',bindings_sha256=sha(OUT/'bindings.json'),performed=[r['case'] for r in results],unrun=[n for n in jobs if n not in [r['case'] for r in results]],first_stage_passed=admitted,all_sources_repeat_gate=len(results)==8 and all(r['evaluation']['gate'] for r in results),result_hashes={r['case']:sha(OUT/r['case']/'result.json') for r in results},actual_fits=0,solution_claim=False));print('N107 terminal',len(results),'fits; first-stage',admitted,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker':worker(Path(sys.argv[2]))
    else:main()
