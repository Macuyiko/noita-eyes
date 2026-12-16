from clip_graph import *
D=Path(__file__)
def embed(binary,cap):
    feat=features(data);L=ct.CDLL(str(Path(tempfile.gettempdir())/'clipembed.dll'))
    t=time.monotonic()
    def work(src):
        n=len(src)//5;buf=(ct.c_int*n)()
        L.test_range(src,feat,n,cap,buf)
        return list(buf)
    with ThreadPoolExecutor(12) as pool:
        out=list(itertools.chain.from_iterable(pool.map(work,[binary[i:i+5000] for i in range(0,len(binary),5000)])))
    print(len(out),sum(max(0,x) for x in out),Counter(x for x in out if x<0),time.monotonic()-t,flush=True)
    return out
if __name__=='__main__':
    source=PTH.with_suffix('.bin').read_bytes()
    out=embed(source,1000)
    D.with_suffix('.bin').write_bytes(b''.join(source[i*5:i*5+5] for i,x in enumerate(out) if x<0))
    D.with_suffix('.json').write_text(json.dumps(Counter(out)))
