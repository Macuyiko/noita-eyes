import hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
from engine import anneal,prior
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();meta_path=P/sys.argv[1];output=P/sys.argv[2];assert not output.exists();meta=json.loads(meta_path.read_text());assert set(meta)=={'input_npz','input_sha256','model_npz','model_sha256','fit_seed','restarts','proposals','seconds'} and meta['restarts']==16 and meta['proposals']==1000000 and meta['seconds']==600
inp=P/meta['input_npz'];mp=P/meta['model_npz'];assert sha(inp)==meta['input_sha256'] and sha(mp)==meta['model_sha256'];z=np.load(inp);M=np.load(mp);assert set(z.files)=={'raw','prev','starts','lengths','windows','pw','ps'} and set(M.files)=={'quad','p1','mono'} and len(z['raw'])==sum(z['lengths'])==688 and all(z['raw'][i]!=z['prev'][i] for i in range(688) if z['prev'][i]>=0)
model={'size':len(M['p1']),'quad_scores':M['quad'],'unigrams':M['p1']};started=time.perf_counter();profiles=[];status='HEURISTIC_CANDIDATE'
for restart in range(16):
    if time.perf_counter()-started>=600:status='UNKNOWN_INCOMPLETE';break
    result=anneal(z['raw'],z['prev'],z['windows'],z['pw'],z['ps'],M['quad'],M['mono'],M['p1'],1000000,meta['fit_seed']+restart,restart!=0,False,False);C=result[1].tolist();F=result[2].tolist();q=[C.index(c) for c in range(83)];plain=[]
    for at,n in zip(z['starts'],z['lengths']):
        row=[]
        for i in range(at,at+n):rank=q[int(z['raw'][i])];code=rank-int(z['prev'][i]>=0 and q[int(z['prev'][i])]<rank);row.append(F[code])
        plain.append(np.array(row,dtype=np.int64))
    score=prior.score_segments(plain,model);assert math.isclose(result[0],score['total'],abs_tol=1e-5) and sum(result[3])==1000000;key={'C':C,'F':F};profiles.append({'restart':restart,'seed':meta['fit_seed']+restart,'proposals':1000000,'C':C,'F':F,'key_sha256':prior.digest(key),'score':score,'kernel_best_score':float(result[0]),'attempts_by_class':result[3].tolist(),'accepted_by_class':result[4].tolist()});print(json.dumps({'restart_complete':restart,'training_score':score['total'],'elapsed_seconds':time.perf_counter()-started}),flush=True)
selected=max(range(len(profiles)),key=lambda i:profiles[i]['score']['total']) if profiles else None;r={'status':status,'profiles':profiles,'selected_profile':selected,'seconds':time.perf_counter()-started,'input_metadata_sha256':sha(meta_path),'input_npz_sha256':sha(inp),'model_npz_sha256':sha(mp),'engine_sha256':sha(P/'engine.py'),'worker_sha256':sha(Path(__file__)),'safety_scope':'600seconds checked only between restarts; no hard native deadline'};output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':status,'selected_profile':selected,'seconds':r['seconds'],'completed_restarts':len(profiles)}),flush=True)
