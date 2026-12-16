import time
import numpy as np
import gpu
from common import sha,save,digest

def tables(positions,rows):
    # Vectorized position-count identity; physical-deck audit remains separate.
    n=131070;initial=np.repeat(positions.astype(np.int16),2,axis=0)
    initial[1::2]=82-initial[1::2];table=np.empty((n,sum(map(len,rows))),dtype=np.uint8);valid=np.ones(n,dtype=bool);at=0
    for row in rows:
        last={}
        for j,c in enumerate(row):
            if c in last:
                rank=sum(t>last[c] for t in last.values());assert rank>0;table[:,at]=rank-1
            else:
                before=np.zeros(n,dtype=np.int16)
                for previous in last:before+=initial[:,previous]<initial[:,c]
                rank=len(last)+initial[:,c]-before
                valid&=rank>0;table[:,at]=np.maximum(rank-1,0)
            last[c]=j;at+=1
    indices=np.flatnonzero(valid);return table[valid].copy(order='C'),indices

def fit(rows,pos,quad,p,fitseed,folder,log):
    started=time.monotonic();table,indices=tables(pos,rows);lengths=list(map(len,rows));np.save(folder/'valid_candidate_indices.npy',indices);np.save(folder/'rank_table.npy',table)
    log('TABLE_READY');engine=gpu.Engine(table,lengths,quad,p);rng=np.random.default_rng(fitseed);records=[]
    def run(e,steps,initial):
        seeds=rng.integers(1,2**32,size=e.n,dtype=np.uint32);e.initialize(initial,seeds,steps)
        for start in range(0,steps,1000):
            if time.monotonic()-started>=1200:raise TimeoutError('N113 frozen worker wall budget')
            e.advance(start,min(1000,steps-start))
        snap=e.snapshot();fresh=gpu.score_maps(e.table,snap['best'],e.w,quad,e.mono)
        error=float(np.max(np.abs(fresh-snap['totals'][:,1])));assert error<1e-5
        return snap['best'].astype(np.uint8),fresh,seeds,snap['accepted'],error
    merged=None;scores=None
    for restart in range(2):
        keys=rng.choice(len(p),size=(len(table),82),p=p).astype(np.int32)
        best,value,seeds,acc,error=run(engine,50000,keys);path=folder/f'screen{restart}.npz'
        np.savez(path,maps=best,scores=value,proposal_seeds=seeds,accepted=acc,initial_maps=keys.astype(np.uint8))
        records.append(dict(stage='screen',restart=restart,path=path.name,sha256=sha(path),rows=len(table),steps=50000,fresh_score_error=error,accepted=int(acc.sum())))
        if merged is None:merged=best.copy();scores=value.copy()
        else:
            improve=value>scores;merged[improve]=best[improve];scores[improve]=value[improve]
        log(f'SCREEN{restart}_EXIT')
    order=np.lexsort((indices,-scores))[:256];pool=indices[order];np.save(folder/'pool_indices.npy',pool)
    # Free screen device buffers before allocating the pooled refinement engine.
    del engine;gpu.cp.get_default_memory_pool().free_all_blocks()
    pooled=np.repeat(table[order],8,axis=0);refine=gpu.Engine(pooled,lengths,quad,p)
    keys=rng.choice(len(p),size=(len(pooled),82),p=p).astype(np.int32);keys[::8]=merged[order]
    best,value,seeds,acc,error=run(refine,250000,keys);path=folder/'refinement.npz'
    np.savez(path,maps=best,scores=value,proposal_seeds=seeds,accepted=acc,initial_maps=keys.astype(np.uint8),candidate_indices=np.repeat(pool,8),restarts=np.tile(np.arange(8),len(pool)))
    records.append(dict(stage='refinement',path=path.name,sha256=sha(path),rows=len(pooled),steps=250000,fresh_score_error=error,accepted=int(acc.sum())))
    # Include warm-start initial screen map in best-of-search via initialize().
    winner=int(np.lexsort((np.tile(np.arange(8),len(pool)),np.repeat(pool,8),-value))[0]);qindex=int(pool[winner//8]);key=best[winner].astype(int).tolist();log('REFINEMENT_EXIT')
    return dict(status='HEURISTIC_CANDIDATE',selected=dict(candidate_index=qindex,deck_seed=qindex//2+1,orientation=qindex%2,mapping=key,map_sha256=digest(key),training_total=float(value[winner]),refinement_row=winner),records=records,valid_candidates=len(indices),table_sha256=sha(folder/'rank_table.npy'),valid_candidate_indices_sha256=sha(folder/'valid_candidate_indices.npy'),pool_sha256=sha(folder/'pool_indices.npy'),seconds=time.monotonic()-started,global_optimum=False)
