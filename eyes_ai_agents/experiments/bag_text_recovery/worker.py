import hashlib,json,random,sys,time
from pathlib import Path
import numba,numpy as np
from engine import anneal,pool_valid
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    jobpath=Path(sys.argv[1]);job=json.loads(jobpath.read_text());out=P/job['output'];assert not out.exists()
    for name,h in job['bindings'].items():assert sha(P/name)==h
    assert sha(P/job['input_npz'])==job['input_sha256'] and sha(P/'model.npz')==job['model_sha256'];z=np.load(P/job['input_npz']);model=np.load(P/'model.npz');started=time.monotonic();records=[];status='COMPLETE'
    for r in range(8):
        if time.monotonic()-started>=600:status='UNKNOWN';break
        letters=list(range(26));random.Random(170700+r).shuffle(letters);initial=np.empty(83,np.int64)
        for pool,c in zip(job['pools'],letters):
            for v in pool:initial[v]=c
        assert all(pool_valid(initial,c,z['raw'],z['starts'],z['lengths']) for c in range(26));tick=time.monotonic();fit=anneal(initial,z['raw'],z['starts'],z['lengths'],z['grams'],z['counts'],model['quad'],model['mono'],250000,170900+r)
        rec={'restart':r,'seed':170900+r,'initial':initial.tolist(),'best_score':float(fit[0]),'best_key':fit[1].tolist(),'final_score':float(fit[2]),'final_key':fit[3].tolist(),'attempts':fit[4].tolist(),'outcomes':fit[5].tolist(),'seconds':time.monotonic()-tick};records.append(rec);print(json.dumps({'case':job['name'],'restart':r,'best_score':rec['best_score'],'outcomes':rec['outcomes'],'seconds':rec['seconds']}),flush=True)
    selected=max(range(len(records)),key=lambda r:(records[r]['best_score'],-r)) if records else None;result={'name':job['name'],'status':status,'records':records,'selected_restart':selected,'mapping':records[selected]['best_key'] if selected is not None else None,'seconds':time.monotonic()-started,'job_sha256':sha(jobpath),'worker_sha256':sha(Path(__file__)),'engine_sha256':sha(P/'engine.py'),'input_sha256':job['input_sha256'],'runtime':{'numpy':np.__version__,'numba':numba.__version__}};out.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
