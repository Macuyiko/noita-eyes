import multiprocessing as mp
import sys
import window_singleton_recovery as base
from window_singleton_recovery import Path,ct,dll,hashlib,here,json,src
def scan(arg):
    a,mask=arg
    counts=(ct.c_int64*4)()
    saved=(ct.c_int*(2048*6))()
    dll.batch(a,mask,base.load([r[1:] for r in base.rows]),counts,saved,2048)
    size=counts[2]+counts[3];assert size<=2048
    return list(counts),[list(saved[i*6:i*6+6]) for i in range(size)]
if __name__=="__main__":
    mask=int(sys.argv[1])
    with mp.Pool(16) as pool:
        result=pool.map(scan,[(a,mask) for a in range(80)],chunksize=1)
    counts=list(map(sum,zip(*(r[0] for r in result))))
    remaining=[g for _,gs in result for g in gs]
    print(counts,flush=True)
    files=[src,Path(__file__),Path(base.__file__),*(here/n for n in ("window_singleton_recovery.c","window_root_recovery.c","fixed_window_classes.c","free_trigger_pair_sample.c","free_trigger_guard.c","free_trigger_scan.c"))]
    (here/f"window_singleton_body_{mask}.json").write_text(json.dumps(dict(mask=mask,counts=counts,keys=remaining,coords="full corpus loaded; common reset at raw1, all 1027 body symbols. normalized cut-one frame.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
