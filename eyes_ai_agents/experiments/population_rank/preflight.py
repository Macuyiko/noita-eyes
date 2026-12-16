"""Independent literal-deck CPU full scores and every proposal acceptance."""
from collections import Counter
import hashlib,json,math,time,traceback
from pathlib import Path
import numpy as np
import engine
HERE=Path(__file__).resolve().parent
def next32(s):
    s^=(s<<13)&0xffffffff;s^=s>>17;s^=(s<<5)&0xffffffff;return s&0xffffffff
def full(rows,q,key,quad,p):
    codes=[];text=[]
    for raw in rows:
        deck=list(map(int,q));one=[];plain=[]
        for card in raw:
            rank=deck.index(card)
            if rank==0:return None
            one.append(rank-1);plain.append(int(key[rank-1]));deck.pop(rank);deck.insert(0,card)
        codes.append(one);text.append(plain)
    a=len(p);counts=Counter(c for row in text for c in row);n=sum(counts.values());vals=[]
    for row in text:
        for j in range(len(row)-3):vals.append(quad[((row[j]*a+row[j+1])*a+row[j+2])*a+row[j+3]])
    score=float(sum(vals))-sum(k*math.log(k/(n*p[c])) for c,k in counts.items())
    return dict(score=score,codes=sum(codes,[]),cache=vals,counts=[counts.get(c,0) for c in range(a)],freq=[sum(row.count(c) for row in codes) for c in range(82)])
def reference(rows,q,key,seed,quad,p,steps,prior_best=None,prior_accepted=None):
    q=q.copy();key=key.copy();state=full(rows,q,key,quad,p);assert state is not None
    bestscore=state['score'] if prior_best is None else prior_best[0];bestq=q.copy() if prior_best is None else prior_best[1].copy();bestkey=key.copy() if prior_best is None else prior_best[2].copy()
    accepted=[0,0] if prior_accepted is None else list(map(int,prior_accepted));categories=Counter();ti=[];td=[]
    for step in range(steps):
        values=[]
        for _ in range(5):seed=next32(seed);values.append(seed)
        r1,r2,r3,r4,r5=values;kind=int(r1%100<45);index=r2%82;second=letter=-1;legal=active=1;take=improved=0;delta=0.
        tq=q.copy();tk=key.copy()
        if kind:
            tq[index],tq[index+1]=tq[index+1],tq[index];trial=full(rows,tq,tk,quad,p)
            legal=active=int(trial is not None)
            if not legal:categories['illegal_q']+=1
        else:
            second=-1 if r3%10<8 else r4%82;old=int(key[index]);letter=r4%len(p) if second<0 else int(key[second]);active=int(letter!=old)
            tk[index]=letter
            if second>=0:tk[second]=old
            trial=full(rows,tq,tk,quad,p)
            if not active:categories['F_noop']+=1
        if active:
            delta=trial['score']-state['score'];temperature=7. if step<256 else .7
            take=int(delta>=0 or (r5+.5)/4294967296<math.exp(delta/temperature))
            name='Q' if kind else ('F_swap' if second>=0 else 'F_reassign');categories[name+('_accept' if take else '_reject')]+=1
            if take:
                q=tq;key=tk;state=trial;accepted[kind]+=1
                if state['score']>bestscore:bestscore=state['score'];bestq=q.copy();bestkey=key.copy();improved=1
        ti.append([kind,index,second,letter,legal,active,take,improved]);td.append([delta,state['score'],bestscore])
    return dict(order=q,key=key,state=state,rng=seed,accepted=accepted,best=(bestscore,bestq,bestkey),ti=ti,td=td,categories=dict(categories))
def invalid_seed():
    for seed in range(1,100000):
        r1=next32(seed);r2=next32(r1)
        if r1%100<45 and r2%82==0:return seed
    raise AssertionError('No engineering fixture seed')
def run():
    started=time.monotonic();rng=np.random.default_rng(117001);cases=[];allcats=Counter();maximum=0.;ties=0;resampling_cases=0
    for a,lengths,n in [(3,[14,9,21],8),(8,[14,9,21],8),(27,[65,67,77,67,90,81,78,79,75],2)]:
        rows=[]
        for length in lengths:
            row=[]
            while len(row)<length:
                c=int(rng.integers(83))
                if not row or c!=row[-1]:row.append(c)
            rows.append(row)
        weights=rng.uniform(.01,1,a**4).reshape(-1,a);quad=np.log(weights/weights.sum(axis=1)[:,None]).ravel();p=rng.uniform(.01,1,a);p/=p.sum()
        orders=engine.legal_orders(rows,n,rng);where=int(np.flatnonzero(orders[0]==rows[0][0])[0]);orders[0,where],orders[0,1]=orders[0,1],orders[0,where]
        maps=rng.choice(a,size=(n,82),p=p).astype(np.int32);seeds=rng.integers(1,2**32,size=n,dtype=np.uint32);seeds[0]=invalid_seed()
        e=engine.Engine(rows,quad,p,orders,maps,seeds);previous=None
        for phase in range(2):
            if phase:
                parents=np.arange(n);parents[1]=0;seeds=rng.integers(1,2**32,size=n,dtype=np.uint32);before=e.snapshot();e.resample(parents,seeds);after=e.snapshot()
                for name in e.fields:assert np.array_equal(after[name],before[name][parents])
                assert np.array_equal(after['rng'],seeds) and len(set(map(int,seeds)))==n
                previous=[previous[i] for i in parents];orders=np.array([v['order'] for v in previous]);maps=np.array([v['key'] for v in previous]);resampling_cases+=1
            initial=e.snapshot()
            for i in range(n):
                literal=full(rows,orders[i],maps[i],quad,p);assert literal is not None
                for field in ['codes','counts','freq']:assert np.array_equal(initial[field][i],literal[field])
                assert np.max(np.abs(initial['cache'][i]-literal['cache']))<1e-12
            e.trace(512)
            for start,count in [(0,127),(127,129),(256,128),(384,128)]:e.advance(7. if start<256 else .7,start,count)
            snap=e.snapshot();ti=engine.cp.asnumpy(e.ti);td=engine.cp.asnumpy(e.td);refs=[]
            for i in range(n):
                ref=reference(rows,orders[i],maps[i],int(seeds[i]),quad,p,512,None if previous is None else previous[i]['best'],None if previous is None else previous[i]['accepted']);refs.append(ref)
                assert np.array_equal(ti[i,:,:7],np.asarray(ref['ti'])[:,:7]),f'Trace a{a} phase{phase} row{i}'
                error=float(np.max(np.abs(td[i]-ref['td'])));maximum=max(maximum,error);assert error<1e-7
                assert np.array_equal(snap['orders'][i],ref['order']) and np.array_equal(snap['maps'][i],ref['key'])
                assert int(snap['rng'][i])==ref['rng'] and np.array_equal(snap['accepted'][i],ref['accepted'])
                for field in ['codes','counts','freq']:assert np.array_equal(snap[field][i],ref['state'][field])
                assert np.max(np.abs(snap['cache'][i]-ref['state']['cache']))<1e-12
                best=full(rows,snap['bestorders'][i],snap['bestmaps'][i],quad,p);assert best is not None and abs(best['score']-ref['best'][0])<1e-7
                if not np.array_equal(snap['bestorders'][i],ref['best'][1]) or not np.array_equal(snap['bestmaps'][i],ref['best'][2]):ties+=1
                allcats.update(ref['categories'])
            fresh=e.fresh_scores();assert np.max(np.abs(fresh-snap['totals']))<1e-7
            for i,ref in enumerate(refs):assert abs(fresh[i,0]-ref['state']['score'])<1e-7 and abs(fresh[i,1]-ref['best'][0])<1e-7
            previous=refs;cases.append(dict(alphabet=a,lengths=lengths,particles=n,phase=phase,proposals=512*n));print('PASS',a,'phase',phase,'particles',n,flush=True)
    # Independent linear-CDF systematic-resampling oracle.
    for trial in range(256):
        n=int(rng.integers(2,40));scores=rng.normal(0,10,n);old=15.;new=float(rng.uniform(.5,15));u=float(rng.random());parents,weights=engine.systematic(scores,old,new,u)
        expected=[]
        for j in range(n):
            point=(j+u)/n;at=0;cumulative=float(weights[0])
            while at<n-1 and point>=cumulative:at+=1;cumulative+=float(weights[at])
            expected.append(at)
        assert np.array_equal(parents,expected)
    needed=['illegal_q','F_noop','Q_accept','Q_reject','F_swap_accept','F_swap_reject','F_reassign_accept','F_reassign_reject'];assert all(allcats[k]>0 for k in needed)
    return dict(status='PASS_MECHANICS_ONLY',cases=cases,proposals=sum(c['proposals'] for c in cases),categories=dict(allcats),max_trace_absolute_error=maximum,equal_score_best_state_ties=ties,cloned_population_continuations=resampling_cases,systematic_resampling_oracle_cases=256,invalid_q_fixture_seed=invalid_seed(),hashes={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['PERF_PROTOCOL.md','population.cu','engine.py','cuda_environment.py','preflight.py']},packages={n:engine.cuda_environment.metadata.version(n) for n in ['cupy-cuda13x','cuda-toolkit','nvidia-cuda-runtime','nvidia-cuda-nvrtc','numpy']},seconds=time.monotonic()-started)
if __name__=='__main__':
    try:result=run()
    except BaseException:
        (HERE/'preflight_failure.json').write_text(json.dumps(dict(status='FAIL',traceback=traceback.format_exc()),indent=2)+'\n');raise
    (HERE/'preflight.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
