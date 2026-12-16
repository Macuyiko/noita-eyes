"""Own N113 kernel host; no corpus loader or recovery truth."""
import os
import cuda_environment
from pathlib import Path
HERE=Path(__file__).resolve().parent
os.environ.setdefault('CUPY_CACHE_DIR',str(HERE/'cupy_cache'))
import cupy as cp
import numpy as np

def windows(lengths):
    out=[];at=0
    for n in lengths:
        out.extend(range(at,at+n-3));at+=n
    return np.array(out,dtype=np.int32)

def monogram(n,p):
    out=np.zeros((len(p),n+1));k=np.arange(1,n+1,dtype=np.float64)
    out[:,1:]=-k[None,:]*np.log(k[None,:]/(n*p[:,None]));return out

def score_maps(table,keys,w,quad,mono,batch=1024):
    out=[];a=len(mono)
    for lo in range(0,len(table),batch):
        q=table[lo:lo+batch];k=keys[lo:lo+batch]
        decoded=np.take_along_axis(k,q.astype(np.int64),axis=1)
        codes=((decoded[:,w]*a+decoded[:,w+1])*a+decoded[:,w+2])*a+decoded[:,w+3]
        values=quad[codes].sum(axis=1)
        for c in range(a):values+=mono[c,np.count_nonzero(decoded==c,axis=1)]
        out.append(values)
    return np.concatenate(out)

class Engine:
    def __init__(self,table,lengths,quad,p):
        self.table=np.ascontiguousarray(table,dtype=np.uint8);self.n,self.t=self.table.shape
        assert self.t==sum(lengths) and self.t<65536 and len(p)<=32 and self.table.max()<83
        self.w=windows(lengths);self.g=len(self.w);self.a=len(p)
        self.quad=np.asarray(quad,dtype=np.float64);self.p=np.asarray(p,dtype=np.float64)
        self.mono=monogram(self.t,self.p)
        assert len(self.quad)==self.a**4 and self.g*4<65536
        source=f'#define T {self.t}\n#define G {self.g}\n#define A {self.a}\n'+(HERE/'profile.cu').read_text()
        self.module=cp.RawModule(code=source,options=('--std=c++17','--fmad=false'),name_expressions=('structure','initialize','advance'))
        self.ks={name:self.module.get_function(name) for name in ('structure','initialize','advance')}
        self.q=cp.asarray(self.table);self.dw=cp.asarray(self.w);self.dq=cp.asarray(self.quad);self.dm=cp.asarray(self.mono)
        self.freq=cp.empty((self.n,83),cp.uint16);self.offset=cp.empty((self.n,84),cp.uint16);self.affected=cp.empty((self.n,4*self.g),cp.uint16)
        self.current=cp.empty((self.n,83),cp.int32);self.best=cp.empty_like(self.current);self.counts=cp.empty((self.n,self.a),cp.int32)
        self.cache=cp.empty((self.n,self.g),cp.float64);self.totals=cp.empty((self.n,2),cp.float64);self.accepted=cp.empty(self.n,cp.uint64)
        self.ks['structure']((self.n,),(32,),(self.q,self.dw,self.freq,self.offset,self.affected));cp.cuda.get_current_stream().synchronize()
    def initialize(self,keys,seeds,steps,trace=False):
        self.rng=cp.asarray(np.asarray(seeds,dtype=np.uint32));assert bool(cp.all(self.rng!=0))
        initial=cp.asarray(np.asarray(keys,dtype=np.int32));assert initial.shape==(self.n,83)
        self.temperatures=cp.asarray(15*np.exp(np.log(.5/15)*np.arange(steps)/max(steps-1,1)))
        self.trace_steps=steps if trace else 0
        self.ti=cp.empty((self.n,steps,4) if trace else (1,),cp.int32)
        self.td=cp.empty((self.n,steps,3) if trace else (1,),cp.float64)
        self.ks['initialize']((self.n,),(32,),(self.q,self.dw,self.freq,self.dq,self.dm,initial,self.current,self.best,self.counts,self.cache,self.totals,self.accepted))
        cp.cuda.get_current_stream().synchronize()
    def advance(self,start,steps):
        assert 0<steps<=1000
        self.ks['advance']((self.n,),(32,),(self.q,self.dw,self.freq,self.offset,self.affected,self.dq,self.dm,self.temperatures,self.current,self.best,self.counts,self.cache,self.totals,self.rng,self.accepted,np.int32(start),np.int32(steps),np.int32(self.trace_steps),self.ti,self.td))
        cp.cuda.get_current_stream().synchronize()
    def snapshot(self):
        return {name:cp.asnumpy(getattr(self,name)) for name in ('current','best','counts','cache','totals','rng','accepted')}
