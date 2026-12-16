"""Run the complementary census in which some possible plaintext bigram could double."""
import json
import multiprocessing as mp
import subprocess
from pathlib import Path
import tempfile
import ctypes as ct
import hashlib
from window_root_recovery import src,rows,here
from window_root_final import run
temp=Path(tempfile.gettempdir())
companion=here/"window_root_census.c"
def sample(a):
    dll=ct.CDLL(str(temp/"eyes_complement1458.dll"))
    train=list(rows.values())
    dll.init((ct.c_int*1440)(*(x for row in train for x in row+[-1]*(160-len(row)))))
    counts=(ct.c_int64*8)()
    saved=(ct.c_int*(5*4096))()
    dll.target(a,(ct.c_int*9)(*map(len,train)),counts,saved,4096)
    count=counts[3]+counts[7]
    assert count<=4096
    return list(counts),[list(saved[i*5:i*5+5]) for i in range(count)]
if __name__=="__main__":
    import sys
    code=companion.read_text()
    predicate="if(bad&special)"
    assert code.count(predicate)==1
    generated=temp/"eyes_window_complement1458.c"
    generated.write_text(code.replace(predicate,"if(!(bad&special))"))
    subprocess.run([sys.argv[1],"cc","-O3","-I",str(here),"-shared",str(generated),"-o",str(temp/"eyes_complement1458.dll")],check=True)
    with mp.Pool(16) as pool:
        out=pool.map(sample,range(80),chunksize=1)
        totals=list(map(sum,zip(*(r[0] for r in out))))
        cases=[g for r in out for g in r[1]]
        final=pool.map(run,cases,chunksize=1)
    prior=json.loads((here/"window_root_census.json").read_bytes())["counts"]
    assert totals[0]+prior[0]==totals[4]+prior[4]==5512860
    assert sum(totals[:4])==sum(totals[4:])==5512860
    counts={n:sum(r["status"]==n for r in final) for n in (-1,0,1)}
    print(totals,counts)
    files=[src,Path(__file__),generated,companion,here/"window_root_final.py",here/"window_root_census.json"]
    (here/"window_root_complement.json").write_text(json.dumps(dict(stages=totals,counts=counts,final=final,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),separators=(",",":")))
