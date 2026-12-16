from fresh_inputs import *
import ctypes as ct,tempfile,time,math,sys
from concurrent.futures import ThreadPoolExecutor
J=Path(__file__)
L=ct.CDLL(str(Path(tempfile.gettempdir())/'clippath.dll'))
def graph(rows):
    e=bytearray(83*83);lag=bytearray(83*83)
    for r in rows.values():
        for i in range(2,len(r)):
            assert r[i-1]!=r[i]
            e[r[i-1]*83+r[i]]=1
            if i>=3:lag[r[i-2]*83+r[i]]=1
    order=sorted(range(83),key=lambda i:-sum(e[i*83+j] or e[j*83+i] for j in range(83)))
    assert any(lag[::84])
    return bytes(e),bytes(order),bytes(lag)
def shapes():
    return sorted({min((z-x)*pow(y-x,-1,83)%83 for x,y,z in itertools.permutations([0,1,k])) for k in range(2,83)}-{2})
def bulk(rows,stream,k,p,cap):
    start=time.monotonic();counts=Counter();left=[];edges,order,lag=graph(rows)
    triples=b"".join(bytes(t) for t in sorted({tuple(r[i:i+3]) for r in rows.values() for i in range(1,len(r)-2)}))
    def part(src):
        n=len(src)//k;buf=(ct.c_int*n)()
        assert L.evalset(edges,order,src,n,cap,buf,k,p,lag,None,triples,len(triples)//3)==n
        return Counter(buf),[src[j*k:j*k+k] for j,v in enumerate(buf) if v<0]
    with ThreadPoolExecutor(12) as pool:
        for hist,rest in pool.map(part,[stream[i:i+50*k] for i in range(0,len(stream),50*k)]):
            counts.update(hist);left.extend(rest)
    print(p,sum(counts.values()),counts[-1],counts[-3],sum(k*v for k,v in counts.items() if k>=0),round(time.monotonic()-start,2),flush=True)
    return counts,b''.join(left)
def stage(rows,stream,k,p,budgets):
    records=[]
    for cap in budgets:
        if not stream:break
        v,stream=bulk(rows,stream,k,p,cap)
        records.append(dict(budget=cap,fit=v[-3],cap=v[-1],cases=sum(v.values()),maxnodes=max(v),nodes=sum(x*n for x,n in v.items() if x>=0)))
    return records,stream

if __name__=='__main__':
    rows=json.loads(C.read_bytes())['full']
    pending=J.with_name('clip_irregular.bin').read_bytes()
    chunks=defaultdict(bytearray)
    for i in range(0,len(pending),5):chunks[pending[i]].extend(pending[i+1:i+5])
    counts={};remain=bytearray()
    for p,src in sorted(chunks.items()):
        counts[p],left=stage(rows,bytes(src),4,p,[20000])
        for i in range(0,len(left),4):remain.extend(bytes([p])+left[i:i+4])
        J.with_suffix('.json').write_text(json.dumps(counts))
        J.with_suffix('.bin').write_bytes(remain)
