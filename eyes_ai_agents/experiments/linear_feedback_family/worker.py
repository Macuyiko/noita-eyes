import sys,time
from common import *
import gpu
path=Path(sys.argv[1]);data=read(path)
assert set(data)=={'raw_prefixes','mode','seed','model_npz','model_json','npz_sha256','model_json_sha256'}
rows=data['raw_prefixes'];assert len(rows)==9 and sum(map(len,rows))==688 and all(0<=v<83 for r in rows for v in r)
assert sha(data['model_npz'])==data['npz_sha256'] and sha(data['model_json'])==data['model_json_sha256']
model=np.load(data['model_npz'],allow_pickle=False);q,p=model['quad_scores'],model['unigrams'];rng=np.random.default_rng(data['seed'])
table=np.array([sum(codec(rows,a),[]) for a in range(83)],dtype=np.uint8);np.save(path.parent/'code_table.npy',table)
engine=gpu.Engine(np.repeat(table,8,axis=0),list(map(len,rows)),q,p);initial=rng.choice(len(p),size=(664,83),p=p).astype(np.int32);seeds=rng.integers(1,2**32,size=664,dtype=np.uint32)
started=time.monotonic();engine.initialize(initial,seeds,250000);events=[]
status='HEURISTIC_CANDIDATE'
for start in range(0,250000,1000):
    if time.monotonic()-started>=600:status='UNKNOWN_TIMEOUT';break
    engine.advance(start,1000)
    if start%50000==0:events.append(dict(start=start,seconds=time.monotonic()-started))
if status=='HEURISTIC_CANDIDATE':
    snap=engine.snapshot();fresh=gpu.score_maps(engine.table,snap['best'],engine.w,q,engine.mono);error=float(np.max(abs(fresh-snap['totals'][:,1])));assert error<1e-5
    np.savez(path.parent/'profiles.npz',maps=snap['best'].astype(np.uint8),scores=fresh,proposal_seeds=seeds,initial_maps=initial.astype(np.uint8),accepted=snap['accepted'],terminal_rng=snap['rng'],accumulated_best=snap['totals'][:,1])
    winner=int(np.lexsort((np.tile(np.arange(8),83),np.repeat(np.arange(83),8),-fresh))[0]);key=snap['best'][winner].astype(int).tolist()
    selected=dict(coefficient=winner//8,restart=winner%8,mapping=key,key_sha256=digest(dict(coefficient=winner//8,mapping=key)),training_total=float(fresh[winner]),row=winner)
else:selected=None;error=None
print(json.dumps(dict(status=status,selected=selected,steps_completed=start+(1000 if status=='HEURISTIC_CANDIDATE' else 0),proposals=166000000 if status=='HEURISTIC_CANDIDATE' else start*664,seconds=time.monotonic()-started,fresh_error=error,events=events,input_sha256=sha(path),model_npz_sha256=sha(data['model_npz']),code={f:sha(HERE/f) for f in ['PROTOCOL.md','worker.py','common.py','gpu.py','profile.cu','cuda_environment.py']},global_optimum=False)),flush=True)
