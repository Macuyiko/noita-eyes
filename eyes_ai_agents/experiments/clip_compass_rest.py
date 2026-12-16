from clip_compass import *
U=Path(__file__)
if __name__=='__main__':
    rows=json.loads(C.read_bytes())['full']
    pending=T.with_suffix('.bin').read_bytes()
    todo=[pending[i:i+6] for i in range(0,len(pending),6)]
    print(len(todo),flush=True)
    t=time.monotonic()
    out=[]
    for limit in (500000,10000000):
        if not todo:break
        q=batch(todo,limit,rows)
        out.append(q)
        U.with_suffix('.json').write_text(json.dumps(out))
        todo=[bytes(x) for x,v in q if v==-1]
        print(limit,Counter(v for x,v in q if v<0),sum(v for x,v in q if v>=0),time.monotonic()-t,flush=True)
