from collections import Counter
import hashlib,json,math,os,subprocess,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;OUT=HERE/'recovery'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def decode(rows,q,f):
    text=[];ranks=[]
    for raw in rows:
        deck=q.copy();word=[];codes=[]
        for c in raw:
            p=deck.index(c);assert p>0;word.append(f[p-1]);codes.append(p-1);deck.pop(p);deck.insert(0,c)
        text.append(word);ranks.append(codes)
    return text,ranks
def score(rows,q,p):
    a=len(p);counts=Counter(c for row in rows for c in row);n=sum(counts.values());value=sum(q[((row[j]*a+row[j+1])*a+row[j+2])*a+row[j+3]] for row in rows for j in range(len(row)-3));return float(value-sum(k*math.log(k/(n*p[c])) for c,k in counts.items()))
def main():
    assert not (OUT/'index.json').exists();prep=read(OUT/'preparation.json')
    for name,h in prep['code'].items():assert sha(HERE/name)==h
    for i in [0,1]:
        folder=OUT/f'plant{i}';source=read(folder/'source.json');text,ranks=decode(source['raw_rows'],source['initial_order'],source['mapping']);assert text==source['plain'] and ranks==source['rank_codes'];assert sha(folder/'source.json')==prep['sources'][f'plant{i}'] and sha(folder/'input.json')==prep['inputs'][f'plant{i}']
    save(OUT/'pre_fit_bindings.json',dict(preparation_sha256=sha(OUT/'preparation.json'),source_body_roundtrip_cells=2054,run_sha256=sha(HERE/'run_recovery.py')))
    results=[]
    for i in [0,1]:
        folder=OUT/f'plant{i}';started=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker_recovery.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8');save(folder/'live_process.json',dict(pid=p.pid,parent_pid=os.getpid(),start=started,parent_deadline=1000));print('START plant',i,'pid',p.pid,flush=True);killed=False;kill=None
        try:stdout,stderr=p.communicate(timeout=1000)
        except subprocess.TimeoutExpired:
            if p.poll() is None:
                killed=True;k=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=k.returncode,stdout=k.stdout,stderr=k.stderr)
            stdout,stderr=p.communicate()
        (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');fit=json.loads(stdout) if p.returncode==0 and not killed else None;ev=dict(recovery_gate=False)
        if fit and fit['status']=='HEURISTIC_CANDIDATE':
            source=read(folder/'source.json');sel=fit['selected'];text,ranks=decode(source['raw_rows'],sel['initial_order'],sel['mapping']);cuts=prep['cuts'];prefix=[r[:c] for r,c in zip(text,cuts)];suffix=[r[c:] for r,c in zip(text,cuts)];inp=read(folder/'input.json');m=np.load(inp['model_npz'],allow_pickle=False);quad,unigrams=m['quad_scores'],m['unigrams'];metadata=read(inp['model_json']);training=score(prefix,quad,unigrams);held=score(suffix,quad,unigrams);assert abs(training-sel['training_total'])<1e-5
            good=[sum(a==b for row,truth,c in zip(text,source['plain'],cuts) for a,b in zip(row[:c] if part==0 else row[c:],truth[:c] if part==0 else truth[c:])) for part in (0,1)];baseline=max(score([[a]*len(row) for row in suffix],quad,unigrams) for a in range(27));ev=dict(correct=good,totals=[679,348],training_total=training,suffix_total=held,constant_suffix=baseline,recovery_gate=good[0]>=.9*679 and good[1]>=.9*348 and held>baseline,frozen_body_text=dict(zip(prep['names'],[''.join(metadata['alphabet'][c] for c in row) for row in text])),exact_q_recovered=sel['initial_order']==source['initial_order'])
        result=dict(case=f'plant{i}',fit=fit,evaluation=ev,exitcode=p.returncode,reaped=p.poll() is not None,kill_requested=killed,kill_record=kill,elapsed_seconds=time.monotonic()-started,hashes={name:sha(folder/name) for name in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl'] if (folder/name).exists()});save(folder/'result.json',result);results.append(result);print('DONE plant',i,'correct',ev.get('correct'),'gate',ev['recovery_gate'],'seconds',round(result['elapsed_seconds'],3),flush=True)
    save(OUT/'index.json',dict(experiment='N118',performed=['plant0','plant1'],both_passed=all(r['evaluation']['recovery_gate'] for r in results),Noita_fits=0,controls_fitted=0,result_hashes={r['case']:sha(OUT/r['case']/'result.json') for r in results},pre_fit_bindings_sha256=sha(OUT/'pre_fit_bindings.json'),solution_claim=False));print('N118 terminal, both gates',all(r['evaluation']['recovery_gate'] for r in results),flush=True)
if __name__=='__main__':main()
