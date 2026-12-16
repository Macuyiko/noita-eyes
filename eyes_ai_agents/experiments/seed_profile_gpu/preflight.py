"""Literal full-rescoring reference; random data only, no target/LM imports."""
import hashlib,json,math,time,traceback
from pathlib import Path
from collections import Counter
import numpy as np
import gpu
HERE=Path(__file__).resolve().parent

def next32(s):
    s^=(s<<13)&0xffffffff;s^=s>>17;s^=(s<<5)&0xffffffff
    return s&0xffffffff

def full(q,key,w,quad,p):
    # Independent full decode/Counter prior; no affected-set or cache deltas.
    text=[int(key[int(x)]) for x in q];a=len(p)
    vals=np.array([quad[((text[j]*a+text[j+1])*a+text[j+2])*a+text[j+3]] for j in w])
    counts=Counter(text);prior=-sum(n*math.log(n/(len(text)*p[c])) for c,n in counts.items())
    return float(sum(vals))+prior,vals,counts

def reference(q,key,seed,w,quad,p,steps):
    key=key.copy();total,cache,counts=full(q,key,w,quad,p);best=total;bk=key.copy();ti=[];td=[];acc=0;categories=Counter()
    for step in range(steps):
        draws=[]
        for _ in range(4):seed=next32(seed);draws.append(seed)
        r1,r2,r3,r4=draws;first=r1%82;second=-1 if r2%10<8 else r3%82
        old=int(key[first]);letter=r3%len(p) if second<0 else int(key[second]);take=0;delta=0.
        if old!=letter:
            trial=key.copy();trial[first]=letter
            if second>=0:trial[second]=old
            new,vc,lc=full(q,trial,w,quad,p);delta=new-total
            temperature=15*math.exp(math.log(.5/15)*step/max(steps-1,1))
            take=int(delta>=0 or (r4+.5)/4294967296<math.exp(delta/temperature))
            categories[('swap' if second>=0 else 'reassign')+('_accepted' if take else '_rejected')]+=1
            if take:
                key=trial;total=new;cache=vc;counts=lc;acc+=1
                if total>best:best=total;bk=key.copy()
        else:categories['no_op']+=1
        ti.append([first,second,letter,take]);td.append([delta,total,best])
    return dict(current=key,best=bk,total=total,bestscore=best,cache=cache,counts=counts,rng=seed,accepted=acc,ti=ti,td=td,categories=dict(categories))

def run():
    started=time.monotonic();rng=np.random.default_rng(113001);cases=[];maxerr=0.;cats=Counter();ties=0
    for a,lengths,n,integer in [(3,[14,9,21],12,True),(8,[14,9,21],12,False),(27,[65,67,77,67,90,81,78,79,75],2,False)]:
        table=rng.integers(0,82,size=(n,sum(lengths)),dtype=np.uint8)
        weights=rng.uniform(.01,1,a**4);quad=rng.integers(-20,1,size=a**4).astype(np.float64) if integer else np.log(weights/weights.reshape(-1,a).sum(axis=1).repeat(a))
        p=rng.uniform(.01,1,a);p/=p.sum();engine=gpu.Engine(table,lengths,quad,p)
        freq=gpu.cp.asnumpy(engine.freq);offset=gpu.cp.asnumpy(engine.offset);affected=gpu.cp.asnumpy(engine.affected)
        for row,q in enumerate(table):
            assert np.array_equal(freq[row],np.bincount(q,minlength=82))
            for c in range(82):
                expected=[g for g,j in enumerate(engine.w) if c in q[j:j+4]]
                assert expected==affected[row,offset[row,c]:offset[row,c+1]].tolist()
        previous=None
        for warm in (False,True):
            initial=previous.copy() if warm else rng.choice(a,size=(n,82),p=p).astype(np.int32)
            seeds=rng.integers(1,2**32,size=n,dtype=np.uint32);steps=512
            engine.initialize(initial,seeds,steps,trace=True)
            for start,count in [(0,127),(127,257),(384,128)]:engine.advance(start,count)
            snap=engine.snapshot();ti=gpu.cp.asnumpy(engine.ti);td=gpu.cp.asnumpy(engine.td)
            for row,q in enumerate(table):
                ref=reference(q,initial[row],int(seeds[row]),engine.w,quad,p,steps)
                assert np.array_equal(ti[row],ref['ti']),f'proposal/accept row{row} a{a} warm{warm}'
                err=float(np.max(np.abs(td[row]-ref['td'])));maxerr=max(maxerr,err);assert err<1e-7
                assert np.array_equal(snap['current'][row],ref['current'])
                assert snap['rng'][row]==ref['rng'] and snap['accepted'][row]==ref['accepted']
                assert np.array_equal(snap['counts'][row],[ref['counts'].get(c,0) for c in range(a)])
                assert np.max(np.abs(snap['cache'][row]-ref['cache']))<1e-12
                fresh,_,_=full(q,snap['best'][row],engine.w,quad,p)
                assert abs(fresh-ref['bestscore'])<1e-7 and abs(fresh-snap['totals'][row,1])<1e-7
                if not np.array_equal(snap['best'][row],ref['best']):ties+=1
                cats.update(ref['categories'])
            audited=gpu.score_maps(table,snap['best'],engine.w,quad,engine.mono)
            assert np.max(np.abs(audited-snap['totals'][:,1]))<1e-7
            cases.append(dict(alphabet=a,lengths=lengths,rows=n,warm=warm,proposals=n*steps,integer_quad=integer))
            previous=snap['best']
            print(f'CHECK a={a} warm={warm} rows={n} PASS',flush=True)
    assert all(cats[k]>0 for k in ['swap_accepted','swap_rejected','reassign_accepted','reassign_rejected','no_op'])
    packages={name:gpu.cuda_environment.metadata.version(name) for name in ['cupy-cuda13x','cuda-toolkit','nvidia-cuda-nvrtc','nvidia-cuda-runtime','numpy','cuda-pathfinder']}
    props=gpu.cp.cuda.runtime.getDeviceProperties(0)
    return dict(status='PASS',cases=cases,proposals=sum(c['proposals'] for c in cases),categories=dict(cats),max_trace_absolute_error=maxerr,equal_score_best_map_ties=ties,
                packages=packages,device=props['name'].decode(),runtime=gpu.cp.cuda.runtime.runtimeGetVersion(),driver=gpu.cp.cuda.runtime.driverGetVersion(),
                hashes={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['PERF_PROTOCOL.md','preflight.py','gpu.py','profile.cu','cuda_environment.py']},seconds=time.monotonic()-started)

if __name__=='__main__':
    try:result=run()
    except BaseException:
        result=dict(status='FAIL',traceback=traceback.format_exc())
        (HERE/'preflight_failure.json').write_text(json.dumps(result,indent=2)+'\n');raise
    (HERE/'preflight.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
