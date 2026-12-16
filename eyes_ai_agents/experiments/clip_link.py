from clip_five import *
import ctypes as ct,tempfile,time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
B=Path(__file__)
lib=ct.CDLL(str(Path(tempfile.gettempdir())/'cliplink.dll'))
gs=sorted(graph(data,es),key=lambda x:-len(x[0]))
def fields(data,es,labels):
    def triple(k,i):return [i,data[k][i],data[k][i-1]]
    ties=[triple(a,i)+triple(b,j) for (a,i),(b,j),*_ in es if data[a][i] in labels]
    reads=[triple(a,i) for a,row in data.items() for i in range(1,len(row)) if row[i] in labels]
    return len(ties),len(reads),bytes(sum(ties+reads,[]))
def pack(labels,rows,f):
    nt,nr,extra=f
    return bytes([len(labels),len(rows)%256,len(rows)//256,nt,nr%256,nr//256]+labels)+b''.join(map(bytes,rows))+extra
cache=[fields(data,es,g[0]) for g in gs]
def scan(src,orig,cap,m,limit):
    z=(ct.c_uint64*8)()
    v=lib.linkscan(src,orig,cap,m,limit,z)
    assert v in (-1,0,1)
    return [v,z[0],list(z)[1:1+m]]
@lru_cache(None)
def block(i,s,q):
    return pack(gs[i][0],list(shapes(gs[i],s,q)),cache[i])
def test(case,cap=37,limit=5000000,m=4):
    s,q=case
    src=b''.join(block(i,s,tuple(q) if i in (0,2,4,5,6) else (0,)*5) for i in range(m))
    orig=bytes(clock(s,q,t) for t in range(160))
    return [s,q,*scan(src,orig,cap,m,limit)]
if __name__=='__main__':
    cases=json.loads(A.with_suffix('.json').read_bytes())
    start=time.monotonic()
    with ThreadPoolExecutor(10) as pool:
        out=[]
        for i,r in enumerate(pool.map(test,cases)):
            out.append(r)
            if i%400==0:print(i,Counter(x[2] for x in out),round(time.monotonic()-start,1),flush=True)
    print(Counter(x[2] for x in out),sum(x[3] for x in out))
    B.with_suffix('.json').write_text(json.dumps(out))

