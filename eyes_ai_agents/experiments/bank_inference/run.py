import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import kernel

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def seed(kind,i):return int.from_bytes(hashlib.sha256(f'N91|20261103|{kind}|{i}'.encode()).digest()[:8],'big')

def generate(lengths):
    cases=[]
    for i in range(4):
        rng=random.Random(seed('plant',i));deck=list(range(83));rng.shuffle(deck);k=rng.randrange(83);S=sorted(rng.sample([p for p in range(83) if p!=k],26));rows=[];slots=[]
        for length in lengths:
            d=list(deck);row=[];q=[]
            for _ in range(length):p=rng.choice(S);q.append(p);c=d.pop(p);row.append(c);d.insert(k,c)
            rows.append(row);slots.append(q)
        perm=list(range(83));random.Random(seed('rename',i)).shuffle(perm);H=deck[k];order=[b for b in range(83) if b!=H]
        for renamed in [False,True]:
            transform=perm if renamed else list(range(83));key=dict(deck=[transform[c] for c in deck],depth=k,active=S)
            source=dict(rows=[[transform[c] for c in row] for row in rows],slots=slots,key=key,plant_seed=seed('plant',i),rename_seed=seed('rename',i),renaming=transform,
                        key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest())
            name=f'plant{i}_'+('renamed' if renamed else 'original');folder=OUT/name;folder.mkdir();save(folder/'source.json',source)
            payload=dict(rows=[row[:-10] for row in source['rows']],n=83,H=transform[H],label_order=[transform[b] for b in order],seed=seed('search',i));save(folder/'input.json',payload)
            cases.append(dict(name=name,source=source,input=payload))
    return cases

def evaluate(fit,c):
    if fit is None:return dict(bank_gate=False,reason='NO_RESULT')
    source=c['source'];data=c['input'];key=source['key'];H=data['H'];left=set(fit['left']);trueleft=set(key['deck'][:key['depth']]);other=set(range(83))-{H}-trueleft
    exact=left==trueleft or left==other;coverage=len({c for row in data['rows'] for c in row});events,_=kernel.prepare(source['rows'],83,H,data['label_order']);bank=int(fit['best_bank']);k=len(left)
    counts=[0,0];correct=[[0,0],[0,0]]
    for b,mask,total,i,j in events:
        isleft=bool(bank>>b&1);rank=1+((bank&mask).bit_count() if isleft else total-(bank&mask).bit_count());slot=k-rank if isleft else k+rank;part=int(j>=len(data['rows'][i]));counts[part]+=1
        truth=source['slots'][i][j]
        for gauge in [0,1]:correct[gauge][part]+=int(slot==(82-truth if gauge else truth))
    complete=fit['status']=='COMPLETE_SCHEDULE' and fit['cost_calls']==160008 and fit['proposals']==160000
    return dict(bank_gate=bool(exact and coverage==83 and complete),exact_banks_mod_reflection=exact,training_raw_coverage=coverage,
                repeated_prefix_cells=counts[0],repeated_suffix_cells=counts[1],repeated_correct_by_gauge=correct,
                whole_key_claim=False,first_events_predicted=False,meaning_claim=False)

def execute(c):
    folder=OUT/c['name'];start=time.monotonic();process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    save(folder/'live_process.json',dict(pid=process.pid,parent_pid=os.getpid(),deadline=210,start=start));killed=False;kill=None
    try:stdout,stderr=process.communicate(timeout=210)
    except subprocess.TimeoutExpired:
        if process.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=process.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    fit=json.loads(stdout) if process.returncode==0 and not killed else None
    report=dict(case=c['name'],fit=fit,evaluation=evaluate(fit,c),elapsed=time.monotonic()-start,exitcode=process.returncode,reaped=process.poll() is not None,
        parent_deadline=210,kill_requested=killed,kill_record=kill,hashes={f:sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json']})
    save(folder/'result.json',report);print(c['name'],'score',fit['best_cost'] if fit else None,'bankgate',report['evaluation']['bank_gate'],'seconds',report['elapsed'],flush=True);return report

def main():
    pre=json.loads((OUT/'preflight.json').read_text());assert pre['status']=='PASS'
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(corpus.read_text())['full'];lengths=[len(full[n]) for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];assert sum(lengths)==1036
    cases=generate(lengths);save(OUT/'bindings.json',dict(code={f:sha(HERE/f) for f in ['PROTOCOL.md','kernel.py','preflight.py','worker.py','run.py']},
        token_kernel_sha256=sha(ROOT/'experiments/bank_tokens/tokens.py'),corpus_sha256=sha(corpus),preflight_sha256=sha(OUT/'preflight.json'),
        inputs={c['name']:sha(OUT/c['name']/'input.json') for c in cases},sources={c['name']:sha(OUT/c['name']/'source.json') for c in cases}))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(execute,cases))
    equivariance=True
    for i in range(4):
        a,b=results[2*i]['fit'],results[2*i+1]['fit']
        fields=['status','best_bank','best_cost','abstract_events_sha256','initials','improvements','history','cost_calls','proposals','accepts']
        equivariance &= bool(a and b and all(a[f]==b[f] for f in fields))
    gate=all(r['evaluation']['bank_gate'] for r in results) and equivariance
    save(OUT/'index.json',dict(experiment='N91',all4_original_bank_gate=all(r['evaluation']['bank_gate'] for r in results[::2]),
        controls_equivariant=equivariance,admission_gate=gate,actual_fits=0,solution_claim=False,bindings_sha256=sha(OUT/'bindings.json'),
        result_hashes={r['case']:sha(OUT/r['case']/'result.json') for r in results}))
    print('N91bank-only admission',gate,'actual fits0',flush=True)
if __name__=='__main__':main()
