import gzip
import hashlib
import itertools
import json
import math
import random
import time
from pathlib import Path

import numpy as np
from numba import njit


HERE=Path(__file__).resolve().parent
CORPUS=HERE.parents[1]/'data/corpus.json'
CAPS=(29,29,7,7,7)
N=83


def sha(body):
    return hashlib.sha256(body).hexdigest()


def phase_mask(bits):
    twice,thrice=bits&3,bits&28
    return (twice if twice in (1,2) else 0) | (thrice if thrice in (4,8,16) else 0)


@njit
def hall(demands, capacities, subset_masks):
    for mask in range(1,32):
        need=0
        for choices in range(1,32):
            if choices & mask == choices:
                need+=demands[choices]
        if need>subset_masks[mask]:
            return False
    return True


@njit
def scan(first,masks,lengths,options,capacities,subset_masks,max_sets):
    panels,n=first.shape
    out=np.empty((max_sets,4+panels),np.int16)
    flags=np.zeros(4,np.int16)
    by_phase=np.zeros(4,np.int16)
    positions=np.empty(panels,np.int16)
    staged=np.zeros(n,np.uint8)
    demands=np.zeros(32,np.int16)
    chosen=np.empty(4,np.int16)
    success=0
    phase_only=0
    compatible_pool=0
    phase_maps=0
    for a in range(n-3):
        chosen[0]=a
        for b in range(a+1,n-2):
            chosen[1]=b
            for c in range(b+1,n-1):
                chosen[2]=c
                for d in range(c+1,n):
                    chosen[3]=d
                    flags.fill(-1)
                    by_phase.fill(-1)
                    accepted=True
                    assigned=0
                    for p in range(panels):
                        where=lengths[p]
                        winner=-1
                        for ix in range(4):
                            before=first[p,chosen[ix]]
                            if before<where:
                                where=before
                                winner=ix
                        positions[p]=where
                        if winner<0:
                            continue
                        phase=where%4
                        if flags[winner] in (-1,phase) and by_phase[phase] in (-1,winner):
                            assigned+=flags[winner]==-1
                            flags[winner]=phase
                            by_phase[phase]=winner
                        else:
                            accepted=False
                            break
                    if not accepted:
                        continue
                    phase_only+=1
                    staged.fill(0)
                    for p in range(panels):
                        for card in range(n):
                            staged[card]|=masks[p,positions[p],card]
                    demands.fill(0)
                    for card in range(n):
                        code=staged[card]
                        if not code:
                            continue
                        allowed=options[code]
                        if not allowed:
                            accepted=False
                            break
                        demands[allowed]+=1
                    if not accepted:
                        continue
                    compatible_pool+=1
                    if not hall(demands,capacities,subset_masks):
                        continue
                    out[success,:4]=chosen
                    out[success,4:]=positions
                    success+=1
                    missing=4-assigned
                    phase_maps+=24 if missing==4 else 6 if missing==3 else 2 if missing==2 else 1
    return out[:success],phase_only,compatible_pool,phase_maps


def arrays(rows,n):
    lengths=np.array([len(r) for r in rows],np.int16)
    matrix=np.empty((len(rows),n),np.int16)
    counts=np.zeros((len(rows),max(lengths)+1,n),np.uint8)
    for i,row in enumerate(rows):
        matrix[i,:]=len(row)
        for t,card in enumerate(row):
            if matrix[i,card]==len(row):
                matrix[i,card]=t
            counts[i,t+1,:]=counts[i,t,:]
            counts[i,t+1,card]|=(1<<(t%2))|(4<<(t%3))
    return matrix,counts,lengths


def phase_summary(output,lengths,offset):
    columns=output[:,4:]
    hist=[]
    for i,last in enumerate(lengths):
        counts=np.bincount(columns[:,i],minlength=last+1)
        live=[(p+offset,int(n)) for p,n in enumerate(counts[:-1]) if n]
        hist.append(dict(frequencies=live,absent=int(counts[-1])))
    minima=np.min(columns,axis=1) if len(columns) else np.array([],np.int16)
    simultaneous={str(t):int(np.count_nonzero(minima>=t)) for t in (1,2,3,4,5,6,8,10,12,16,20)}
    return hist,simultaneous


def plant(lengths,seed,force_absent):
    rng=random.Random(seed)
    deck=rng.sample(range(N),N)
    slots=list(range(N))
    pools=[slots[:4]]
    end=4
    for size in [2]*29+[3]*7:
        pools.append(slots[end:end+size])
        end+=size
    book=[rng.sample(slots,N),rng.sample(slots,N)]
    rows=[]
    spaces=[]
    words=[]
    for i,length in enumerate(lengths):
        text=[0 if j>3 and rng.random()<0.13 else rng.randrange(1,37) for j in range(length)]
        if force_absent and i==2:
            text=[rng.randrange(1,37) for j in range(length)]
        t=0
        prev=None
        state=deck.copy()
        cipher=[]
        for p in text:
            pool=pools[p]
            j=t%len(pool)
            card=state[pool[j]]
            if card==prev:
                card=state[pool[(j+1)%len(pool)]]
            prev=card
            cipher.append(card)
            if p==0:
                state=[state[j] for j in book[t%2]]
                t=0
            else:
                t+=1
        words.append(text)
        rows.append(cipher)
        spaces.append(next((j for j,p in enumerate(text) if not p),len(text)))
    return dict(seed=seed,rows=rows,first=spaces,space_labels=deck[:4],root=deck,
                deck_sha256=sha(bytes(deck)),linear_pools=pools,updates=book,words=words)


def exhaustive_tiny(seed):
    rng=random.Random(seed)
    cases=[]
    for _ in range(180):
        caps=tuple(rng.randrange(3) for _ in range(5))
        candidates=[rng.choice((1,2,4,8,16,5,9,17,6,10,18)) for _ in range(rng.randrange(1,8))]
        expected=any(all(assign.count(i)<=caps[i] for i in range(5))
                     for assign in itertools.product(*[[j for j in range(5) if opt>>j&1] for opt in candidates]))
        bins=np.bincount(candidates,minlength=32).astype(np.int16)
        subset=np.array([sum(caps[i] for i in range(5) if q>>i&1) for q in range(32)],np.int16)
        assert hall(bins,np.asarray(caps,np.int16),subset)==expected
        cases.append(expected)
    return dict(cases=len(cases),feasible=sum(cases))


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)
    rows=[full['full'][k] for k in full['names']]
    lengths=list(map(len,rows))
    assert sum(lengths)==1036
    fullplant=plant(lengths,1218001,False)
    bodyplant=plant([n-1 for n in lengths],1218002,True)
    rng=random.Random(1218003)
    rename=rng.sample(range(N),N)
    options=np.array([phase_mask(i) for i in range(32)],np.uint8)
    subset=np.array([sum(CAPS[i] for i in range(5) if q>>i&1) for q in range(32)],np.int16)
    prior=(HERE.parent/'post_r3_screen'/'run.py').read_bytes()
    assert b'POOL_SIZES[" "] = 4' in prior
    out=dict(corpus_sha256=sha(raw),source_sha256=sha(Path(__file__).read_bytes()),
             prior_sha256=sha(prior),tiny=exhaustive_tiny(1218009),
             controls=[fullplant,bodyplant],rename=rename,cases={})

    def run(label,data,offset,control=None):
        first,masks,n=np_arrays=arrays(data,N)
        start=time.perf_counter()
        found,phase,pools,orders=scan(*np_arrays,options,np.asarray(CAPS,np.int16),subset,math.comb(N,4))
        elapsed=time.perf_counter()-start
        hist,simultaneous=phase_summary(found,n,offset)
        if control is not None:
            arr=np.asarray(sorted(control['space_labels']),np.int16)
            matches=found[(found[:,:4]==arr).all(axis=1)]
            assert len(matches)==1 and matches[0,4:].tolist()==control['first']
        raw_table=found.astype('<i2').tobytes()
        (HERE/(label+'.i16.gz')).write_bytes(gzip.compress(raw_table,mtime=0))
        case=dict(offset=offset,sets=len(found),phase_compatible=phase,local_pool_compatible=pools,
                  phase_orders=orders,histograms=hist,minimum_all=simultaneous,table_sha256=sha(raw_table),
                  seconds=elapsed,data_sha256=sha(json.dumps(data).encode()),lengths=n.tolist())
        out['cases'][label]=case
        print(label,{k:v for k,v in case.items() if k not in ('histograms','lengths','data_sha256','table_sha256')},
              flush=True)
        return found

    run('plant_raw0',fullplant['rows'],0,fullplant)
    truth=run('plant_raw1',bodyplant['rows'],1,bodyplant)
    renamed=run('plant_raw1_relabel',[[rename[c] for c in row] for row in bodyplant['rows']],1)
    truth_rename={(tuple(sorted(rename[c] for c in r[:4])),tuple(r[4:])) for r in truth}
    assert truth_rename=={(tuple(r[:4]),tuple(r[4:])) for r in renamed}
    out['renamed_sets_verified']=len(renamed)
    run('eyes_raw0',rows,0)
    run('eyes_raw1',[r[1:] for r in rows],1)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
