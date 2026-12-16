import multiprocessing as mp
from window_root_recovery import ct,hashlib,here,json,Path,rows,src,tempfile
def screen(a):
    dll=ct.CDLL(str(Path(tempfile.gettempdir())/"eyes_census1458.dll"))
    train=list(rows.values())
    dll.init((ct.c_int*1440)(*(x for row in train for x in row+[-1]*(160-len(row)))))
    counts=(ct.c_int64*8)()
    saved=(ct.c_int*(5*4096))()
    dll.target(a,(ct.c_int*9)(*map(len,train)),counts,saved,4096)
    count=counts[3]+counts[7]
    assert count<=4096
    return list(counts),[list(saved[i*5:i*5+5]) for i in range(count)]
if __name__=="__main__":
    with mp.Pool(16) as pool:
        result=pool.map(screen,range(80),chunksize=1)
    totals=list(map(sum,zip(*(r[0] for r in result))))
    assert sum(totals[:4])==sum(totals[4:])==5512860
    survivors=[g for r in result for g in r[1]]
    print(totals,len(survivors))
    files=[src,Path(__file__),*(here/n for n in ("window_root_census.c","window_root_recovery.c","window_root_recovery.py","fixed_window_classes.c","free_trigger_pair_sample.c","free_trigger_guard.c","free_trigger_scan.c"))]
    (here/"window_root_census.json").write_text(json.dumps(dict(counts=totals,order="by large then small trigger: unconditional double, one-card or matching, shared gate propagation, open",survivors=survivors,
      hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},coords="raw0 shared reset all nine previously exposed panels, physical slots 0..24 and 50..57"),indent=2))
