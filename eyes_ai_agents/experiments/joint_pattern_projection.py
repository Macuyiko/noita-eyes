"""Enumerate projected E4/E5 equality patterns for the first seven post-fork reads."""
from itertools import product
from multiprocessing import Pool
from joint_key_free_reserve import args,cnf,different,initial,root,used,witness,here,src,key,Path,hashlib,json,Solver

def group(prefix):
    records=[]
    with Solver(name="cadical195",bootstrap_with=cnf) as solver:
        for tail in product((0,1),repeat=3):
            word=prefix+tail
            solver.set_phases([z if initial[i]==x else -z for (x,i),z in root.items()])
            solver.conf_budget(18000)
            ok=solver.solve_limited(assumptions=[different[21+i] if b else -different[21+i] for i,b in enumerate(word)])
            deck=None
            if ok:
                digest=witness(solver)
                data=used[digest]
                assert word==tuple(int(i in data["differences"]) for i in range(22,29))
                deck=data["deck"]
            records.append(("".join(map(str,word)),ok,deck))
    return records

if __name__=="__main__":
    assert args.shape or args.untrained
    with Pool(12) as pool:
        records=[item for block in pool.map(group,product((0,1),repeat=4)) for item in block]
    counts=[sum(ok is value for _,ok,_ in records) for value in (True,False,None)]
    print(counts,flush=True)
    suffix="shape" if args.shape else "untrained"
    (here/f"joint_pattern_{suffix}.json").write_text(json.dumps(dict(records=records,counts=counts,coords="raw1 shared body reset; raw22:29; 1=different",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,key,Path(__file__),here/"joint_key_free_reserve.py")}),separators=(",",":")))
