import gzip
import itertools
import json
import random
import time
from pathlib import Path

import numpy as np
from numba import njit

from run import CAPS, CORPUS, HERE, N, arrays, hall, phase_mask, sha


@njit
def match_set(first,masks,lengths,previous,labels,options,subset):
    pos=np.empty(len(lengths),np.int16)
    chosen=np.full(len(lengths),-1,np.int16)
    flags=np.full(4,-1,np.int16)
    inverse=np.full(4,-1,np.int16)
    for i,length in enumerate(lengths):
        where=length
        who=-1
        for j,c in enumerate(labels):
            if first[i,c]<where:
                where=first[i,c]
                who=j
        pos[i]=where
        chosen[i]=who
        if who<0 or where==0:
            continue
        phase=where%4
        if (flags[who]>=0 and flags[who]!=phase) or (inverse[phase]>=0 and inverse[phase]!=who):
            return False,pos
        flags[who]=phase
        inverse[phase]=who
    phase_ok=False
    for zero in range(4):
        if flags[zero] not in (-1,0) or inverse[0] not in (-1,zero):
            continue
        one=inverse[1]
        valid=True
        for i,t in enumerate(pos):
            who=chosen[i]
            if t!=0 or who<0:
                continue
            if previous[i]!=labels[zero]:
                if who!=zero:
                    valid=False
                    break
            else:
                if who==zero or flags[who] not in (-1,1) or (one>=0 and one!=who):
                    valid=False
                    break
                one=who
        if valid:
            phase_ok=True
            break
    if not phase_ok:
        return False,pos
    staged=np.zeros(N,np.uint8)
    for i,t in enumerate(pos):
        for c in range(N):
            staged[c]|=masks[i,t,c]
    demand=np.zeros(32,np.int16)
    for code in staged:
        if code:
            allowed=options[code]
            if not allowed:
                return False,pos
            demand[allowed]+=1
    return hall(demand,np.asarray(CAPS,np.int16),subset),pos


@njit
def find_first(matrix,table,lengths,previous,quartets,options,subset):
    for i,labels in enumerate(quartets):
        match,positions=match_set(matrix,table,lengths,previous,labels,options,subset)
        if match:
            return i,positions
    return -1,np.empty(0,np.int16)


def displacement_bound(row,previous):
    limits=[]
    for size in (2,3):
        labels={0:previous}
        count=0
        for t,c in enumerate(row):
            phase=(t+1)%size
            if phase in labels and labels[phase]!=c:
                break
            if phase not in labels and c in labels.values():
                break
            labels[phase]=c
            count+=1
        limits.append(count)
    return max(limits)


def synthetic_guard(seed):
    rng=random.Random(seed)
    checked=0
    for size in (2,3):
        for take in range(1,15):
            ids=rng.sample(range(N),size)
            prefix=[ids[(t+1)%size] for t in range(take)]
            assert displacement_bound(prefix,ids[0])==take
            fresh=next(c for c in range(N) if c not in ids)
            assert displacement_bound(prefix+[fresh],ids[0])>=take
            checked+=1
    return checked


def cohort_arrays(rows,previous):
    matrix,table,lengths=arrays(rows,N)
    fallback=[displacement_bound(r,p) for r,p in zip(rows,previous)]
    for i,(row,limit) in enumerate(zip(rows,fallback)):
        table[i,:,:]=0
        for t in range(limit,len(row)):
            table[i,t+1]=table[i,t]
            table[i,t+1,row[t]]|=(1<<(t%2))|(4<<(t%3))
    return matrix,table,lengths,np.array(previous,np.int16),fallback


def frozen_histories(tag,proof):
    raw=gzip.decompress((HERE/(tag+'.i16.gz')).read_bytes())
    assert sha(raw)==proof['cases'][tag]['table_sha256']
    table=np.frombuffer(raw,dtype='<i2').reshape(-1,13)
    return sorted(set(map(tuple,table[:,4:].tolist())))


def main():
    solid=(HERE/'result.json').read_bytes()
    previous_result=json.loads(solid)
    source=CORPUS.read_bytes()
    assert sha(source)==previous_result['corpus_sha256']
    raw=json.loads(source)
    names=raw['names']
    eyes=[raw['full'][name] for name in names]
    assert sum(map(len,eyes))==1036
    options=np.array([phase_mask(i) for i in range(32)],np.uint8)
    subset=np.array([sum(CAPS[i] for i in range(5) if q>>i&1) for q in range(32)],np.int16)
    quartets=np.array(list(itertools.combinations(range(N),4)),np.int16)
    data={'plant_raw0':previous_result['controls'][0]['rows'],
          'plant_raw1':previous_result['controls'][1]['rows'],
          'eyes_raw0':eyes,'eyes_raw1':[r[1:] for r in eyes]}
    out=dict(corpus_sha256=sha(source),prior_sha256=sha(solid),code_sha256=sha(Path(__file__).read_bytes()),
             engine_sha256=sha((HERE/'run.py').read_bytes()),tests=synthetic_guard(1218005),cases={})
    for tag,rows in data.items():
        histories=frozen_histories(tag,previous_result)
        lengths=list(map(len,rows))
        cases={}
        start=time.perf_counter()

        def cohort(first,parity):
            return tuple((i,t) for i,t in enumerate(first) if t<lengths[i] and t%2==parity)

        def evaluate(group):
            if group in cases:
                return cases[group]
            tails=[rows[i][t+1:] for i,t in group]
            prior=[rows[i][t] for i,t in group]
            if not group:
                return dict(pass_test=True)
            matrix,masks,n,prev,bounds=cohort_arrays(tails,prior)
            index,register=find_first(matrix,masks,n,prev,quartets,options,subset)
            record=dict(group=group,pass_test=index>=0,fallback_bounds=bounds,previous=prior)
            if index>=0:
                record.update(labels=quartets[index].tolist(),second_body=register.tolist())
            cases[group]=record
            return record

        if tag.startswith('plant'):
            cap=previous_result['controls'][int(tag[-1])]
            assert tuple(cap['first']) in histories
            for parity in (0,1):
                group=cohort(cap['first'],parity)
                if not group:
                    continue
                deck=[cap['root'][i] for i in cap['updates'][parity]]
                tails=[rows[i][t+1:] for i,t in group]
                past=[rows[i][t] for i,t in group]
                a,b,c,d,_=cohort_arrays(tails,past)
                fits,positions=match_set(a,b,c,d,np.array(sorted(deck[:4]),np.int16),options,subset)
                genuine=[next((j for j,v in enumerate(cap['words'][i][t+1:]) if v==0),len(rows[i])-t-1)
                         for i,t in group]
                assert fits and positions.tolist()==genuine
        survivors=[]
        for first in histories:
            valid=all(evaluate(cohort(first,p))['pass_test'] for p in (0,1))
            if valid:
                survivors.append(first)
        out['cases'][tag]=dict(histories=len(histories),surviving=len(survivors),survivors=survivors,
                               cohorts=list(cases.values()),evaluated=len(cases),
                               seconds=time.perf_counter()-start,
                               longest_first=max(map(min,survivors)) if survivors else None)
        print(tag,len(histories),len(survivors),len(cases),sum(not r['pass_test'] for r in cases.values()),
              out['cases'][tag]['seconds'],flush=True)
    (HERE/'second.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
