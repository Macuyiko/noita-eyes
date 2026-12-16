from clip_five_steps import *
F=Path(__file__)
def batch(source,limit,rows):
    e,o,l=graph(rows)
    triples=b''.join(bytes(t) for t in sorted({tuple(r[i:i+3]) for r in rows.values() for i in range(1,len(r)-2)}))
    def one(case):
        p,s=case[0],case[1:];v=ct.c_int()
        assert L.evalset(e,o,s,1,limit,ct.byref(v),5,p,l,None,triples,len(triples)//3)==1
        return [list(case),v.value]
    with ThreadPoolExecutor(12) as pool:
        return list(pool.map(one,source))
if __name__=='__main__':
    rows=json.loads(C.read_bytes())['full']
    pending=A.with_suffix('.bin').read_bytes()
    src=[pending[i:i+6] for i in range(0,len(pending),6)]
    print(len(src),flush=True)
    t=time.monotonic();out=batch(src,1500000,rows)
    print(Counter(v for x,v in out if v<0),sum(v for x,v in out if v>=0),time.monotonic()-t)
    F.with_suffix('.json').write_text(json.dumps(out))
