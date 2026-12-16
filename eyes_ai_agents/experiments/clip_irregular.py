from fresh_inputs import *
import ctypes as ct,tempfile,time,math,sys
from concurrent.futures import ThreadPoolExecutor
J=Path(__file__)
L=ct.CDLL(str(Path(tempfile.gettempdir())/'clipirregular.dll'))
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
    def part(src):
        n=len(src)//k;buf=(ct.c_int*n)()
        assert L.evalset(edges,order,src,n,cap,buf,k,p,lag,None)==n
        return Counter(buf),[src[j*k:j*k+k] for j,v in enumerate(buf) if v<0]
    with ThreadPoolExecutor(12) as pool:
        for hist,rest in pool.map(part,[stream[i:i+500*k] for i in range(0,len(stream),500*k)]):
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
    if len(sys.argv)>1:
        stream=b''.join(map(bytes,itertools.combinations(range(83),4)))
        out={};rest=bytearray()
        for p in shapes():
            out[p],left=stage(rows,stream,4,p,[500])
            for i in range(0,len(left),4):rest.extend(bytes([p])+left[i:i+4])
            J.with_suffix('.json').write_text(json.dumps(out))
            J.with_suffix('.bin').write_bytes(rest)
    else:
        rng=random.Random(2139)
        for k in [4,5]:
            stream=b''.join(bytes(rng.sample(range(83),k)) for _ in range(50000))
            for p in [3,8,19]:stage(rows,stream,k,p,[500,10000])

