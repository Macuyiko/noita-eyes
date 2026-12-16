from fresh_inputs import *
import ctypes as ct,tempfile,time,math,sys
from concurrent.futures import ThreadPoolExecutor
J=Path(__file__)
L=ct.CDLL(str(Path(tempfile.gettempdir())/'clipadjacency.dll'))
def graph(rows):
    e=bytearray(83*83)
    for r in rows.values():
        for i in range(2,len(r)):
            assert r[i-1]!=r[i]
            e[r[i-1]*83+r[i]]=1
    order=sorted(range(83),key=lambda i:-sum(e[i*83+j] or e[j*83+i] for j in range(83)))
    return bytes(e),bytes(order)
def bulk(rows,stream,cap):
    start=time.monotonic();counts=Counter();left=[];edges,order=graph(rows)
    def part(src):
        n=len(src)//5;buf=(ct.c_int*n)()
        assert L.check(edges,order,src,n,cap,buf)==n
        return Counter(buf),[src[j*5:j*5+5] for j,k in enumerate(buf) if k<0]
    with ThreadPoolExecutor(12) as pool:
        for i,(hist,rest) in enumerate(pool.map(part,[stream[i:i+2500] for i in range(0,len(stream),2500)])):
            counts.update(hist);left.extend(rest)
            if i%2000==1999:print(i,len(left),round(time.monotonic()-start,1),flush=True)
    print(sum(counts.values()),counts[-1],counts[-3],sum(k*v for k,v in counts.items() if k>=0),time.monotonic()-start,flush=True)
    return counts,b''.join(left)
if __name__=='__main__':
    rows=json.loads(C.read_bytes())['full']
    if len(sys.argv)>1:
        it=itertools.combinations(range(83),5)
        stream=b''.join(iter(lambda:b''.join(map(bytes,itertools.islice(it,100000))),b''))
        assert len(stream)==5*math.comb(83,5)
        counts,rest=bulk(rows,stream,5000)
        J.with_suffix('.json').write_text(json.dumps(counts))
        J.with_suffix('.bin').write_bytes(rest)
    else:
        stream=J.with_name('clip_embed_retry.bin').read_bytes()
        bulk(rows,stream,1000)

