import hashlib
from pathlib import Path
import time
import numpy as np
from numba import njit
import codec
from common import digest,layout,monogram,score
from primitives import anneal

@njit(cache=True)
def scan(table,key,quad,mono,windows):
    size=mono.shape[0];result=np.empty(len(table),dtype=np.float64);counts=np.zeros(size,dtype=np.int64)
    for row in range(len(table)):
        counts[:]=0
        for j in range(table.shape[1]):counts[key[table[row,j]]]+=1
        value=0.
        for j in windows:
            a=key[table[row,j]];b=key[table[row,j+1]];c=key[table[row,j+2]];d=key[table[row,j+3]];value+=quad[((a*size+b)*size+c)*size+d]
        for v in range(size):value+=mono[v,counts[v]]
        result[row]=value
    return result
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def split(values,lengths):
    out=[];at=0
    for n in lengths:out.append(values[at:at+n]);at+=n
    assert at==len(values);return out
def fit(raw_prefixes,pos,quad,p,seed,folder,log=lambda s:None):
    started=time.monotonic();lengths=[len(row) for row in raw_prefixes];alltable,valid=codec.tables(pos,*codec.layout(raw_prefixes));indices=np.flatnonzero(valid);table=alltable[indices];del alltable;tablehash=hashlib.sha256(memoryview(table)).hexdigest();mono=monogram(sum(lengths),p);windows=[];at=0
    for n in lengths:windows.extend(range(at,at+n-3));at+=n
    windows=np.array(windows,dtype=np.int64);np.save(folder/'valid_candidate_indices.npy',indices);log('TABLE_READY');phases=[];macros=[]
    # Compilation warmup is not an optimization candidate.
    warm=np.zeros(82,dtype=np.int64);g,c,a,s=layout(split(table[0],lengths));anneal(g,c,a,s,quad,mono,p,warm,0,seed);scan(table[:1],warm,quad,mono,windows);log('WARMUP_EXIT')
    for restart in range(4):
        rng=np.random.default_rng(seed+restart);key=rng.choice(len(p),size=82,p=p).astype(np.int64);rowindex=int(rng.integers(len(indices)))
        for macro in range(4):
            if time.monotonic()-started>=600:return dict(status='UNKNOWN_TIMEOUT',phases=phases,macros=macros,seconds=time.monotonic()-started,table_sha256=tablehash)
            arrays=split(table[rowindex],lengths);g,c,a,s=layout(arrays);oldkey=key.copy();value,key,accepted=anneal(g,c,a,s,quad,mono,p,key,250000,seed+16*restart+macro);checked=score([key[row] for row in arrays],quad,p);assert abs(value-checked['total'])<1e-5
            qindex=int(indices[rowindex]);first=dict(restart=restart,macro=macro,phase='letter',candidate_index=qindex,deck_seed=qindex//2+1,orientation=qindex%2,mapping=key.tolist(),map_sha256=digest(key.tolist()),training_score=checked);phases.append(first);log(f'R{restart}_M{macro}_LETTER_EXIT')
            scores=scan(table,key,quad,mono,windows);best=int(np.argmax(scores));vector=folder/f'scan_r{restart}_m{macro}.npz';np.savez_compressed(vector,scores=scores);newq=int(indices[best]);nextscore=score([key[row] for row in split(table[best],lengths)],quad,p);assert abs(scores[best]-nextscore['total'])<1e-5 and scores[best]+1e-5>=checked['total'];second=dict(restart=restart,macro=macro,phase='seed',candidate_index=newq,deck_seed=newq//2+1,orientation=newq%2,mapping=key.tolist(),map_sha256=digest(key.tolist()),training_score=nextscore);phases.append(second)
            macros.append(dict(restart=restart,macro=macro,anneal_seed=seed+16*restart+macro,initial_map_sha256=digest(oldkey.tolist()),initial_candidate_index=qindex,accepted=int(accepted),proposals=250000,valid_candidates=len(indices),scan_max_row=best,scan_max_score=float(scores[best]),scan_file=vector.name,scan_sha256=sha(vector)));rowindex=best;log(f'R{restart}_M{macro}_SEED_EXIT')
    selected=max(range(len(phases)),key=lambda i:phases[i]['training_score']['total']);chosen=phases[selected];return dict(status='HEURISTIC_CANDIDATE',selected_phase=selected,selected=chosen,phases=phases,macros=macros,table_sha256=tablehash,valid_candidate_indices_sha256=sha(folder/'valid_candidate_indices.npy'),valid_candidates=len(indices),seconds=time.monotonic()-started,global_optimum=False)
