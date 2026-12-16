from hold2_size import *
src=Path(__file__)
def warm(rows,w):
    tok=trace(rows)
    reads=defaultdict(list);edges=defaultdict(list)
    rot=w['rot'];X={x:j for j,x in enumerate(w['deck']) if j<82}
    for a,b,l,r in windows:
        phases={}
        for name in (a,b):
            p=0
            for i,y in enumerate(w['tapes'][name],1):
                c=rot.index(w['shifts'][str(y)])
                if i>=2:
                    t=tok[name,i]
                    assert X[t]==(y+p)%82
                    phases[name,i]=p
                    reads[t].append((p,c))
                p=(p+rot[c])%82
        for i in range(l,r):
            if w['tapes'][a][i-1]!=w['tapes'][b][i-1]:continue
            u,v=tok[a,i],tok[b,i];d=phases[b,i]-phases[a,i]
            edges[u].append((v,d));edges[v].append((u,-d))
    t=package(random.Random(225700),reads,edges)
    pos0=bytes(X[next(iter(q))]for q in t[1])
    winner=99
    for j in range(16):
        pos=ctypes.create_string_buffer(pos0)
        size=layout(t[0],pos,1,2048,227000+2*j)
        if size<winner:
            winner=size;key=reconstruct(rows,tok,(0,-1,rot,t,None),pos.raw,size)
    assert winner<=len(w['shifts'])
    return winner,key
def run(job):
    r,status,first=job
    deep=work((r,status),True)
    options=[(v['size'],tag,v['w']) for tag,v in [('first',first),('deep',deep)]if 'size'in v]
    if 'w'in r:
        rows=generate(r['m'],r['seed']) if r['m'] else real
        k,key=warm(rows,r['w'])
        deep['warm']=k;options.append((k,'warm',key))
    if options:
        deep['best'],deep['source'],deep['key']=min(options)
    return deep
if __name__=='__main__':
    records=list(map(json.loads,src.with_name('hold2_null.jsonl').read_text().splitlines()))
    first=list(map(json.loads,src.with_name('hold2_size.jsonl').read_text().splitlines()))
    statuses=json.loads(src.with_name('hold2_null_audit.json').read_bytes())['status']
    assert len(records)==len(statuses)==len(first)==1001
    with ProcessPoolExecutor(max_workers=10)as ex,src.with_suffix('.jsonl').open('w')as stream:
        for i,r in enumerate(ex.map(run,zip(records,statuses,first))):
            print(json.dumps(r),file=stream,flush=True)
            if i%100==0:print(i,r.get('size'),r.get('warm'),r.get('best'),flush=True)
