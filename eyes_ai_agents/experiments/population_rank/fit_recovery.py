import hashlib,json,time
from pathlib import Path
import numpy as np
import engine
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fit(rows,quad,p,fit_seed,folder,log):
    started=time.monotonic();rng=np.random.default_rng(fit_seed);n=8192;epochs=128;steps=10000
    q=engine.legal_orders(rows,n,rng);maps=rng.choice(len(p),size=(n,82),p=p).astype(np.int32);seeds=rng.integers(1,2**32,size=n,dtype=np.uint32)
    e=engine.Engine(rows,quad,p,q,maps,seeds);scores=e.fresh_scores();ancestry=np.arange(n,dtype=np.int32);records=[];global_best=None;total_accepted=0
    def save_pool(epoch,scores,extras):
        nonlocal global_best
        pool=dict(orders=engine.cp.asnumpy(e.orders),maps=engine.cp.asnumpy(e.maps).astype(np.uint8),bestorders=engine.cp.asnumpy(e.bestorders),bestmaps=engine.cp.asnumpy(e.bestmaps).astype(np.uint8),fresh_scores=scores,accumulated_totals=engine.cp.asnumpy(e.totals),rng_after=engine.cp.asnumpy(e.rng),accepted_after=engine.cp.asnumpy(e.accepted),ancestry=ancestry.copy(),**extras)
        error=float(np.max(np.abs(pool['fresh_scores']-pool['accumulated_totals'])));assert error<1e-5
        path=folder/f'epoch{epoch:03d}.npz';np.savez(path,**pool);winner=int(np.argmax(scores[:,1]));value=float(scores[winner,1])
        if global_best is None or value>global_best['training_total']:
            q=pool['bestorders'][winner].astype(int).tolist();f=pool['bestmaps'][winner].astype(int).tolist();key_hash=hashlib.sha256(json.dumps([q,f],separators=(',',':')).encode()).hexdigest()
            global_best=dict(epoch=epoch,particle=winner,training_total=value,initial_order=q,mapping=f,key_sha256=key_hash)
        records.append(dict(epoch=epoch,path=path.name,sha256=sha(path),max_fresh_current=float(scores[:,0].max()),max_fresh_best=value,fresh_drift=error,unique_ancestors=len(set(ancestry.tolist()))))
        return pool
    pool=save_pool(0,scores,dict(initial_proposal_seeds=seeds));log('INITIALIZED')
    for epoch in range(epochs):
        old=15*np.exp(np.log(.5/15)*epoch/epochs);new=15*np.exp(np.log(.5/15)*(epoch+1)/epochs);u=float(rng.random());parents,weights=engine.systematic(scores[:,0],old,new,u);seeds=rng.integers(1,2**32,size=n,dtype=np.uint32)
        before=pool['accepted_after'][parents].copy();ancestry=ancestry[parents];e.resample(parents,seeds)
        for start in range(0,steps,1000):
            if time.monotonic()-started>=900:raise TimeoutError('N118 frozen900sworker cap')
            e.advance(float(new),start,1000)
        scores=e.fresh_scores();pool=save_pool(epoch+1,scores,dict(parents=parents.astype(np.int32),weights=weights,resample_u=np.float64(u),old_temperature=np.float64(old),new_temperature=np.float64(new),rng_before=seeds,accepted_before=before))
        increase=pool['accepted_after']-before;assert np.all(increase.sum(axis=1)<=steps);accepted=int(increase.sum());total_accepted+=accepted;records[-1].update(accepted_moves=accepted,unique_parents=len(set(parents.tolist())),effective_sample_size=float(1/np.sum(weights**2)))
        if (epoch+1)%8==0:log(f'EPOCH{epoch+1}_BEST{global_best["training_total"]:.6f}')
    return dict(status='HEURISTIC_CANDIDATE',selected=global_best,records=records,particles=n,epochs=epochs,steps_per_epoch=steps,proposals=n*epochs*steps,accepted_moves=total_accepted,seconds=time.monotonic()-started,global_optimum=False)
