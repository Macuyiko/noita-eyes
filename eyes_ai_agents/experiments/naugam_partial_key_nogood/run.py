import collections
import ctypes as C
import hashlib
import itertools
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PARAM=(83,33,8,41)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def native(labels,initial,ct,param=PARAM,cap=100000,ms=3000):
    lib=C.CDLL(str(HERE/'project.dll'));lib.project.argtypes=[C.c_int]*5+[C.POINTER(C.c_int)]*2+[C.c_int,C.POINTER(C.c_int),C.c_int,C.c_uint64,C.POINTER(C.c_int)]
    arr=lambda v:(C.c_int*len(v))(*v)
    out=(C.c_int*(len(ct)+1))();t=time.monotonic()
    code=lib.project(*param,len(labels),arr(labels),arr(initial),len(ct),arr(ct),cap,ms,out)
    assert code in range(4)
    return dict(status=['UNSAT','PROJECTED_SAT','UNKNOWN_STATES','UNKNOWN_TIME'][code],counts=list(out),seconds=time.monotonic()-t,cap=cap,budget_ms=ms)

def oracle(labels,initial,ct,param):
    p,d,s,k=param;index={c:i for i,c in enumerate(labels)};states={tuple(initial)};counts=[1]
    for eye in ct:
        nxt=set()
        for state in states:
            candidates=[state[index[eye]]]if eye in index else[h for h in range(k)if h not in state]
            for h in candidates:
                if h>=k:continue
                j=(h+d)%p
                nxt.add(tuple(((j if x==h else h if x==j else x)+s)%p for x in state))
        states=nxt;counts.append(len(states))
        if not states:break
    return ('PROJECTED_SAT'if states else'UNSAT'),counts+[-1]*(len(ct)+1-len(counts))

def full_valid(key,ct,param):
    p,d,s,k=param;deck=key[:]
    for eye in ct:
        h=deck.index(eye)
        if h>=k:return False
        j=(h+d)%p;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck
    return True

def preflight():
    rng=random.Random(838999);cases=[];key_checks=0
    for case in range(60):
        p=5 if case<30 else 7;param=(p,rng.randrange(p),rng.randrange(p),rng.randrange(1,p+1))
        key=rng.sample(range(p),p);labels=sorted(rng.sample(range(p),rng.randrange(p+1)));initial=[key.index(c)for c in labels]
        ct=[rng.randrange(p)for _ in range(rng.randrange(1,9))]
        r=native(labels,initial,ct,param);expected,counts=oracle(labels,initial,ct,param)
        assert r['status']==expected and r['counts']==counts
        fixed=dict(zip(initial,labels));slots=[i for i in range(p)if i not in fixed];remaining=[c for c in range(p)if c not in labels];valid=0
        for rest in itertools.permutations(remaining):
            trial=[fixed.get(i)for i in range(p)]
            for i,c in zip(slots,rest):trial[i]=c
            okay=full_valid(trial,ct,param);key_checks+=1;valid+=okay
        assert expected!='UNSAT'or valid==0
        cases.append(dict(param=param,labels=labels,initial=initial,ct=ct,native=r,valid_full_completions=valid))
    return dict(cases=cases,full_key_checks=key_checks,relaxed_false_positives=sum(c['native']['status']=='PROJECTED_SAT'and not c['valid_full_completions']for c in cases))

def main():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(corpus.read_bytes());full=[c['full'][n]for n in c['names']];assert sum(map(len,full))==1036
    kp=ROOT/'experiments/naugam_resync_pairing/actual.json';key=json.loads(kp.read_bytes())['key']
    assert digest(key)=='c8110be846c046e082b6a1a77ffc59eb108939c3c4fac220969126cd977de8c7'
    ct=full[1][1:52];labels=sorted(set(ct));seen=set(full[0][1:50]+full[1][1:50]);assert len(labels)==32 and set(labels)<=seen and len(seen)==38
    assert full_valid(key,ct[:-1],PARAM)and not full_valid(key,ct,PARAM)
    pf=preflight();save('preflight.json',pf);print('PREFLIGHT PASS',pf['full_key_checks'],'full completions',flush=True)
    evaluate=lambda ls:native(ls,[key.index(c)for c in ls],ct)
    baseline=evaluate(labels);assert baseline['status']=='UNSAT'and baseline['counts'][-1]==0
    freq=collections.Counter(ct);order=sorted(labels,key=lambda c:(freq[c],c));kept=labels[:];trials=[]
    for label in order:
        candidate=[c for c in kept if c!=label];result=evaluate(candidate)
        if result['status']=='UNSAT':
            assert result['counts'][-1]==0 and all(x>0 for x in result['counts'][:-1]);kept=candidate
        trials.append(dict(removed_candidate=label,labels=candidate,result=result,deleted=result['status']=='UNSAT'))
        print('DROP',label,result['status'],'retained',len(kept),'peak',max(result['counts']),flush=True)
    final=evaluate(kept);assert final['status']=='UNSAT'
    positive=native(kept,[key.index(c)for c in kept],ct[:-1]);assert positive['status']!='UNSAT'
    renames=[]
    for seed in range(838100,838104):
        mapping=random.Random(seed).sample(range(83),83);newlabels=[mapping[c]for c in kept]
        r=native(newlabels,[key.index(c)for c in kept],[mapping[c]for c in ct]);assert r['status']=='UNSAT'and r['counts']==final['counts']
        renames.append(dict(seed=seed,mapping=mapping,result=r))
    result=dict(parameter=PARAM,key_hash=digest(key),coordinates='raw W1[1:52), zero-based/header-inclusive/half-open; first external',
        ct=ct,initial_labels=labels,joint_fitted_labels=sorted(seen),baseline=baseline,trials=trials,
        nogood=[[c,key.index(c)]for c in kept],final=final,positive=positive,renames=renames,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [corpus,kp,HERE/'PLAN.md',HERE/'run.py',HERE/'project.c',HERE/'project.dll']})
    save('result.json',result)
    print('FINAL',len(kept),'bindings','peak',max(final['counts']),flush=True)

if __name__=='__main__':main()
