from fresh_inputs import *
import math,ctypes as ct,tempfile,time
from concurrent.futures import ThreadPoolExecutor
PTH=Path(__file__)
def features(rows):
    pairs=[{(x,y) for row in rows.values() for x,y in zip(row[1:],row[1+d:])} for d in (1,2,3)]
    edge=pairs[0]
    outs=[{y for u,y in edge if x==u} for x in range(83)]
    ins=[{y for y,u in edge if x==u} for x in range(83)]
    def f(x,y):
        return [sum(int((a,b) in p)<<(2*i+d) for i,p in enumerate(pairs) for d,(a,b) in enumerate([(x,y),(y,x)])),max(len(outs[x]&outs[y]),len(ins[x]&ins[y])),len(outs[x]&ins[y]),len(outs[y]&ins[x])]
    return bytes(sum((f(x,y) for x in range(83) for y in range(83)),[]))
data=json.loads(C.read_bytes())['full']
def lib():
    return ct.CDLL(str(Path(tempfile.gettempdir())/'clipgraph.dll'))
if __name__=='__main__':
    feat=features(data);L=lib()
    def work(start):
        hist=(ct.c_uint64*16)()
        buf=ct.create_string_buffer(5*2000000)
        n=L.batch(start,feat,hist,buf,2000000)
        assert 0<=n<=2000000
        return list(hist),buf.raw[:5*n]
    t=time.monotonic()
    with ThreadPoolExecutor(12) as pool:
        out=list(pool.map(work,range(12)))
    counts=list(map(sum,zip(*(a for a,b in out))))
    print(counts,time.monotonic()-t)
    PTH.with_suffix('.bin').write_bytes(b''.join(b for a,b in out))
    PTH.with_suffix('.json').write_text(json.dumps(counts))
