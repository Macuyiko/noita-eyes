import multiprocessing as mp
from window_root_recovery import ct,dll,hashlib,here,json,Path,process,rows,src
def run(g):
    *swaps,small=g
    train=list(rows.values())
    dll.init((ct.c_int*1440)(*(x for row in train for x in row+[-1]*(160-len(row)))))
    out=(ct.c_int*83)();stats=(ct.c_int*2)()
    status=dll.recover((ct.c_int*9)(*map(len,train)),*swaps,small,5,out,stats)
    record=dict(geometry=g,status=status,nodes=stats[0],sweeps=stats[1])
    if status==1:
        root=[-1]*83
        for x,s in enumerate(out):root[s*25%83]=x
        physical=[s*25%83 for s in swaps]
        assert sorted(root)==list(range(83))
        decoded={n:process(root,physical,small,line,True) for n,line in rows.items()}
        assert all(process(root,physical,small,decoded[n],False)==line for n,line in rows.items())
        record.update(root=root,physical=physical,decoded=decoded)
    return record
if __name__=="__main__":
    survey=here/"window_root_census.json"
    cases=json.loads(survey.read_bytes())["survivors"]
    with mp.Pool(16) as pool:
        results=pool.map(run,cases,chunksize=1)
    counts={n:sum(r["status"]==n for r in results) for n in (-1,0,1)}
    print(counts)
    files=[src,Path(__file__),survey,here/"window_root_recovery.py",here/"window_root_recovery.c"]
    (here/"window_root_final.json").write_text(json.dumps(dict(counts=counts,results=results,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),separators=(",",":")))
