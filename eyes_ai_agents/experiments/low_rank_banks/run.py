"""Bounded low-rank-pattern bank inference; no truth in blind workers."""
import concurrent.futures
import gzip
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import core as C
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N106|20261103|'+s).encode()).digest()[:8],'big')
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def preflight():
    oldpath=ROOT/'experiments/repeat_bank_sat/results/preflight.json';old=read(oldpath)['cases'];cases=[]
    for fixture in list(range(8))+list(range(32,40)):
        d=old[fixture]['input'];_,unique=C.events(d['rows'],5,d['H'],d['label_order']);allbanks=[b for b in range(16) if not b&1]
        for pattern in range(256):
            allowed={v for i,v in enumerate(C.LOW) if pattern>>i&1};prop=C.propagate(unique,5,allowed);accepted=[]
            if prop['status']!='CONFLICT':accepted,_=C.enumerate_banks(unique,5,int(prop['known']),int(prop['ones']),allowed,8)
            expected=[str(bank) for bank in allbanks if all(C.rank(bank,e) in allowed for e in unique)];assert sorted((v['bank'] for v in accepted),key=int)==expected
            cases.append(dict(fixture=fixture,pattern=pattern,propagation=prop,compatible_banks=expected))
    (OUT/'tiny.json.gz').write_bytes(gzip.compress(json.dumps(cases,separators=(',',':')).encode(),mtime=0));save(OUT/'preflight.json',dict(status='PASS',conditions=4096,tiny_sha256=sha(OUT/'tiny.json.gz'),N104_tiny_sha256=sha(oldpath),code={f:sha(HERE/f) for f in ['PROTOCOL.md','core.py','run.py']}));print('N106 preflight PASS4096 complete tiny rank-set conditions.',flush=True)
def oracle_diagnostic():
    prior=ROOT/'experiments/bank_information/results';gifts=read(prior/'preparation.json')['oracle_values'];records=[]
    for i in range(4):
        name=f'plant{i}_original';basepath=ROOT/'experiments/repeat_bank_sat/results'/name/'input.json';data=read(basepath);_,unique=C.events(data['rows'],83,data['H'],data['label_order']);allowed=set(gifts[name]['palette']);p=C.propagate(unique,83,allowed);u=82-int(p['known']).bit_count();accepted=None;evaluated=0
        if p['status']=='CONFLICT':raise AssertionError('Known rank set contradictory')
        if u<=12:accepted,evaluated=C.enumerate_banks(unique,83,int(p['known']),int(p['ones']),allowed,26)
        records.append(dict(source=name,input_sha256=sha(basepath),palette=sorted(allowed),propagation=p,unknown=u,accepted=accepted,evaluated=evaluated,status='EXHAUSTIVE_ORACLE_COMPATIBILITY' if accepted is not None else 'UNKNOWN_UNEXPLORED'))
    save(OUT/'oracle.json',dict(N105_preparation_sha256=sha(prior/'preparation.json'),records=records));print('N106 separate ORACLE propagation',[(r['unknown'],None if r['accepted'] is None else len(r['accepted'])) for r in records],flush=True)
def candidate(j,lengths):
    s=seed(f'candidate|{j}');rng=random.Random(s);deck=list(range(83));rng.shuffle(deck);k=rng.randrange(20,42);S=sorted([0,82]+rng.sample([v for v in range(1,82) if v!=k],24));rows=[];words=[]
    for length in lengths:
        d=list(deck);row=[];word=[]
        for _ in range(length):p=rng.choice(S);c=d.pop(p);d.insert(k,c);row.append(c);word.append(p)
        rows.append(row);words.append(word)
    return dict(candidate=j,generation_seed=s,deck=deck,k=k,S=S,H=deck[k],rows=rows,selectors=words,key_sha256=digest(dict(deck=deck,k=k,S=S)))
def prepare():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';lengths=[len(read(corpus)['full'][n]) for n in NAMES];assert sum(lengths)==1036;sources=[candidate(j,lengths) for j in range(64)];eligibility=[]
    for s in sources:
        coverage=len({v for row in s['rows'] for v in row[:-10]});eligibility.append(dict(candidate=s['candidate'],generation_seed=s['generation_seed'],key_sha256=s['key_sha256'],rows_sha256=digest(s['rows']),coverage=coverage,eligible=coverage==83))
    selected=[s for s,e in zip(sources,eligibility) if e['eligible']][:4];jobs=[]
    if len(selected)==4:
        for i,s in enumerate(selected):
            mapping=list(range(83));random.Random(seed(f'rename|{i}')).shuffle(mapping)
            for kind in ['original','conjugate']:
                source=dict(s)
                if kind=='conjugate':source.update(deck=[mapping[v] for v in s['deck']],H=mapping[s['H']],rows=[[mapping[v] for v in row] for row in s['rows']]);source['key_sha256']=digest(dict(deck=source['deck'],k=source['k'],S=source['S']))
                source.update(kind=kind,selected_index=i,renaming=mapping if kind=='conjugate' else list(range(83)));order=[v for v in range(83) if v!=s['H']]
                if kind=='conjugate':order=[mapping[v] for v in order]
                name=f'plant{i}_{kind}';folder=OUT/name;folder.mkdir();save(folder/'source.json',source);save(folder/'input.json',dict(n=83,cap=26,H=source['H'],label_order=order,rows=[r[:-10] for r in source['rows']],wall=120));jobs.append(name)
    save(OUT/'preparation.json',dict(experiment='N106',corpus_sha256=sha(corpus),lengths=lengths,eligibility=eligibility,selected=[s['candidate'] for s in selected],jobs=jobs,status='PREPARED' if len(selected)==4 else 'FAILED_ELIGIBILITY'));return jobs
def fit(data):
    started=time.monotonic();records,unique=C.events(data['rows'],83,data['H'],data['label_order']);branches=[];evaluated=0;allaccepted=[];unrun=[]
    for pattern in range(256):
        if time.monotonic()-started>=120:unrun=list(range(pattern,256));break
        allowed=C.palette(83,pattern);prop=C.propagate(unique,83,allowed);u=82-int(prop['known']).bit_count();accepted=[];count=0
        if prop['status']=='CONFLICT':status='CONFLICT_CERTIFICATE'
        elif u>12:status='UNKNOWN_UNEXPLORED'
        else:accepted,count=C.enumerate_banks(unique,83,int(prop['known']),int(prop['ones']),allowed,26,pattern);status='EXHAUSTED_SMALL_REMAINDER';allaccepted.extend(dict(v,pattern=pattern) for v in accepted)
        evaluated+=count;branches.append(dict(pattern=pattern,propagation=prop,unknown=u,status=status,evaluated=count,accepted=accepted))
    assert evaluated<=1048576;selected=min(allaccepted,key=lambda v:(v['cost'],int(v['bank']),v['pattern'])) if allaccepted else None
    return dict(status='CANDIDATE' if selected else 'UNKNOWN_NO_CANDIDATE',selected=selected,bank_sha256=digest(selected['bank']) if selected else None,prefix_ranks=[C.rank(int(selected['bank']),e) for e in records] if selected else None,branches=branches,unrun_patterns=unrun,total_bank_evaluations=evaluated,compatible_bank_count=len(allaccepted),seconds=time.monotonic()-started,global_minimum_claim=False,unknown_branch_count=sum(b['status']=='UNKNOWN_UNEXPLORED' for b in branches))
def worker(path):
    data=read(path);assert set(data)=={'n','cap','H','label_order','rows','wall'} and data['n']==83 and data['cap']==26 and data['wall']==120 and len(data['rows'])==9 and sum(map(len,data['rows']))==946
    with (path.parent/'events.jsonl').open('x',encoding='utf-8') as f:f.write(json.dumps(dict(stage='FIT_ENTER',time=time.monotonic()))+'\n')
    result=fit(data);result.update(input_sha256=sha(path),code={f:sha(HERE/f) for f in ['core.py','run.py']})
    with (path.parent/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(stage='FIT_EXIT',time=time.monotonic()))+'\n')
    print(json.dumps(result,separators=(',',':')),flush=True)
def evaluate(result,source,data):
    if not result or not result['selected']:return dict(gate=False,reason='NO_BANK_WITNESS')
    bank=int(result['selected']['bank']);records,_=C.events(source['rows'],83,data['H'],data['label_order']);prefix=[e for e in records if e[4]<len(source['rows'][e[3]])-10];suffix=[e for e in records if e[4]>=len(source['rows'][e[3]])-10]
    def correct(part,sign):return sum(sign*C.rank(bank,e)==source['selectors'][e[3]][e[4]]-source['k'] for e in part)
    sign=max([1,-1],key=lambda s:correct(prefix,s));a=correct(prefix,sign);b=correct(suffix,sign);support={C.rank(bank,e) for e in prefix};inside=sum(C.rank(bank,e) in support for e in suffix);left=set(source['deck'][:source['k']]);agreement=sum(((bank>>i&1) if sign==1 else 1-(bank>>i&1))==int(v in left) for i,v in enumerate(data['label_order']))
    return dict(gate=a>=.95*len(prefix) and b>=.9*len(suffix) and inside>=.9*len(suffix),prefix_correct=a,prefix_total=len(prefix),suffix_correct=b,suffix_total=len(suffix),suffix_support=inside,reflection=sign,bank_agreement=agreement,bank_total=82,first_events_forecast=False)
def execute(name):
    folder=OUT/name;start=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'run.py'),'--worker',str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8');save(folder/'live_process.json',dict(pid=p.pid,parent_pid=os.getpid(),start=start,parent_deadline=150));killed=False;kill=None
    try:stdout,stderr=p.communicate(timeout=150)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;k=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=k.returncode,stdout=k.stdout,stderr=k.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');result=json.loads(stdout) if p.returncode==0 and not killed else None;e=evaluate(result,read(folder/'source.json'),read(folder/'input.json'));record=dict(case=name,result=result,evaluation=e,exitcode=p.returncode,reaped=p.poll() is not None,kill_requested=killed,kill_record=kill,parent_deadline=150,elapsed_seconds=time.monotonic()-start,hashes={f:sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl'] if (folder/f).exists()});save(folder/'result.json',record)
    print(name,'done',result['status'] if result else 'PROCESS_FAILURE','gate',e['gate'],'banks',result['compatible_bank_count'] if result else None,'unexpanded',result['unknown_branch_count'] if result else None,flush=True);return record
def main():
    OUT.mkdir();preflight();oracle_diagnostic();jobs=prepare();assert len(jobs)==8;negative=OUT/'negatives';negative.mkdir();negatives=[]
    for kind in ['truth','suffix']:
        folder=negative/kind;folder.mkdir();data=read(OUT/'plant0_original/input.json')
        if kind=='truth':data['palette']=[1]
        else:data['rows'][0].append(0)
        save(folder/'input.json',data);r=subprocess.run([sys.executable,'-X','utf8','-B',str(HERE/'run.py'),'--worker',str(folder/'input.json')],capture_output=True,text=True,encoding='utf-8',timeout=30);assert r.returncode!=0 and not r.stdout.strip() and not (folder/'events.jsonl').exists();(folder/'stderr.txt').write_text(r.stderr,encoding='utf-8');negatives.append(dict(kind=kind,exitcode=r.returncode,input_sha256=sha(folder/'input.json'),stderr_sha256=sha(folder/'stderr.txt')))
    save(OUT/'bindings.json',dict(code={f:sha(HERE/f) for f in ['PROTOCOL.md','core.py','run.py']},preflight_sha256=sha(OUT/'preflight.json'),oracle_sha256=sha(OUT/'oracle.json'),preparation_sha256=sha(OUT/'preparation.json'),inputs={n:sha(OUT/n/'input.json') for n in jobs},sources={n:sha(OUT/n/'source.json') for n in jobs},negatives=negatives))
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(execute,jobs[:2]))
    admitted=all(r['evaluation']['gate'] for r in results)
    if admitted:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results+=list(pool.map(execute,jobs[2:]))
    save(OUT/'index.json',dict(experiment='N106',bindings_sha256=sha(OUT/'bindings.json'),performed=[r['case'] for r in results],unrun=[n for n in jobs if n not in [r['case'] for r in results]],first_stage_passed=admitted,all_sources_repeat_gate=len(results)==8 and all(r['evaluation']['gate'] for r in results),result_hashes={r['case']:sha(OUT/r['case']/'result.json') for r in results},actual_fits=0,solution_claim=False));print('N106 terminal',len(results),'fits; first stage',admitted,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker':worker(Path(sys.argv[2]))
    else:main()
