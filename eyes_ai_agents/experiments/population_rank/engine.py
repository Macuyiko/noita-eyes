"""N117 own GPU state host. No corpus/source-language loader."""
import cuda_environment
import hashlib,json
from pathlib import Path
import cupy as cp
import numpy as np
HERE=Path(__file__).resolve().parent
def metadata(rows):
    raw=[];first=[];repeat=[];seen_n=[];seen_lo=[];seen_hi=[];windows=[];at=0;positions=[]
    for row in rows:
        last={};lo=hi=0;pos=[-1]*83;windows.extend(range(at,at+len(row)-3))
        for j,c in enumerate(row):
            raw.append(c);first.append(c not in last);seen_n.append(len(last));seen_lo.append(lo);seen_hi.append(hi)
            if c in last:
                p=sum(t>last[c] for t in last.values());assert p>0;repeat.append(p-1)
            else:repeat.append(0);pos[c]=at+j
            if c<64:lo|=1<<c
            else:hi|=1<<(c-64)
            last[c]=j
        positions.append(pos);at+=len(row)
    return dict(raw=np.array(raw,np.uint8),first=np.array(first,np.uint8),repeat=np.array(repeat,np.uint8),seen_n=np.array(seen_n,np.uint8),seen_lo=np.array(seen_lo,np.uint64),seen_hi=np.array(seen_hi,np.uint64),firstpos=np.array(positions,np.int32),windows=np.array(windows,np.int32))
def monogram(n,p):
    out=np.zeros((len(p),n+1));c=np.arange(1,n+1,dtype=np.float64);out[:,1:]=-c[None,:]*np.log(c[None,:]/(n*p[:,None]));return out
def legal_orders(rows,n,rng):
    openings={row[0] for row in rows};orders=[]
    while len(orders)<n:
        q=rng.permutation(83).astype(np.uint8)
        if int(q[0]) not in openings:orders.append(q)
    return np.array(orders,dtype=np.uint8)
def systematic(scores,old_temperature,new_temperature,u):
    assert 0<=u<1 and new_temperature<=old_temperature and old_temperature>0 and new_temperature>0
    values=(1/new_temperature-1/old_temperature)*(scores-np.max(scores));weights=np.exp(values);weights/=weights.sum();cdf=np.cumsum(weights);cdf[-1]=1.
    points=(np.arange(len(scores))+u)/len(scores);parents=np.searchsorted(cdf,points,side='right');assert np.all(parents<len(scores));return parents,weights

class Engine:
    fields=('orders','maps','bestorders','bestmaps','codes','freq','counts','cache','totals','priors','accepted')
    def __init__(self,rows,quad,p,orders,maps,seeds):
        self.rows=rows;self.meta=metadata(rows);self.t=sum(map(len,rows));self.g=len(self.meta['windows']);self.a=len(p);self.n=len(orders);self.p=np.asarray(p,np.float64);self.quad=np.asarray(quad,np.float64)
        assert self.t<32768 and self.a<=32 and len(self.quad)==self.a**4
        assert np.asarray(orders).shape==(self.n,83) and np.asarray(maps).shape==(self.n,82)
        assert np.all(np.sort(orders,axis=1)==np.arange(83)) and np.all((maps>=0)&(maps<self.a))
        self.mono=monogram(self.t,self.p);self.dm=cp.asarray(self.mono);self.dq=cp.asarray(self.quad);self.d={k:cp.asarray(v) for k,v in self.meta.items()}
        source=f'#define T {self.t}\n#define G {self.g}\n#define A {self.a}\n#define P {len(rows)}\n'+(HERE/'population.cu').read_text()
        self.module=cp.RawModule(code=source,options=('--std=c++17','--fmad=false'),name_expressions=('initialize','fresh','advance'));self.ks={k:self.module.get_function(k) for k in ('initialize','fresh','advance')}
        self.orders=cp.asarray(orders,dtype=cp.uint8);self.maps=cp.asarray(maps,dtype=cp.int32);self.bestorders=cp.empty_like(self.orders);self.bestmaps=cp.empty_like(self.maps)
        self.codes=cp.empty((self.n,self.t),cp.int16);self.freq=cp.empty((self.n,82),cp.int32);self.counts=cp.empty((self.n,self.a),cp.int32);self.cache=cp.empty((self.n,self.g),cp.float64)
        self.totals=cp.empty((self.n,2),cp.float64);self.priors=cp.empty(self.n,cp.float64);self.accepted=cp.empty((self.n,2),cp.uint64);self.valid=cp.empty(self.n,cp.int32);self.rng=cp.asarray(seeds,dtype=cp.uint32);assert bool(cp.all(self.rng!=0))
        self.trace_steps=0;self.ti=cp.empty(1,cp.int32);self.td=cp.empty(1,cp.float64)
        args=self.decode_args()+(self.orders,self.maps,self.bestorders,self.bestmaps,self.codes,self.freq,self.counts,self.cache,self.totals,self.priors,self.accepted,self.valid)
        self.ks['initialize']((self.n,),(32,),args);self.sync();assert bool(cp.all(self.valid==1))
    def decode_args(self):return tuple(self.d[k] for k in ('raw','first','repeat','seen_n','seen_lo','seen_hi','windows'))+(self.dq,self.dm)
    def sync(self):cp.cuda.get_current_stream().synchronize()
    def trace(self,steps):
        self.trace_steps=steps;self.ti=cp.empty((self.n,steps,8),cp.int32);self.td=cp.empty((self.n,steps,3),cp.float64)
    def advance(self,temperature,start,steps):
        assert 0<steps<=1000
        args=(self.d['firstpos'],self.d['windows'],self.dq,self.dm,self.orders,self.maps,self.bestorders,self.bestmaps,self.codes,self.freq,self.counts,self.cache,self.totals,self.priors,self.rng,self.accepted,np.float64(temperature),np.int32(start),np.int32(steps),np.int32(self.trace_steps),self.ti,self.td)
        self.ks['advance']((self.n,),(32,),args);self.sync()
    def fresh_scores(self):
        out=[]
        for orders,maps in [(self.orders,self.maps),(self.bestorders,self.bestmaps)]:
            scores=cp.empty(self.n,cp.float64);args=self.decode_args()+(orders,maps,scores,self.valid);self.ks['fresh']((self.n,),(32,),args);self.sync();assert bool(cp.all(self.valid==1));out.append(cp.asnumpy(scores))
        return np.stack(out,axis=1)
    def resample(self,parents,seeds):
        assert np.asarray(parents).shape==(self.n,) and np.all((parents>=0)&(parents<self.n))
        ids=cp.asarray(parents,dtype=cp.int64)
        for name in self.fields:
            arr=getattr(self,name);arr[:]=arr[ids]
        self.rng=cp.asarray(seeds,dtype=cp.uint32);assert bool(cp.all(self.rng!=0));self.sync()
    def snapshot(self):return {name:cp.asnumpy(getattr(self,name)) for name in self.fields+('rng',)}
