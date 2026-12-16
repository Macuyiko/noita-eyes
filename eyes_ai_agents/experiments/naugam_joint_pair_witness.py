"""Construct shared-root witnesses to N827's full sibling-aware pair projection."""
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from hashlib import sha256
from pathlib import Path
import tempfile
import json
import sys
import numpy as np
from numba import njit
from naugam_joint_stutter_root import tape
here=Path(__file__).parent
sys.path.insert(0,str(here/"naugam_two_card_tree"))
import run as native

@njit
def score_sides(pos,rel,a,b):
    v=0
    for c in range(83):
        if c!=a and c!=b:
            v+=(1-rel[a,c,pos[a],pos[c]])+(1-rel[b,c,pos[b],pos[c]])
    return v+1-rel[a,b,pos[a],pos[b]]

@njit(nogil=True)
def seek(initial,rel,seed):
    np.random.seed(seed)
    pos=initial.copy()
    cost=sum([1-rel[a,b,pos[a],pos[b]] for a in range(83) for b in range(a+1,83)])
    low=cost;best=pos.copy()
    for step in range(180000):
        if low==0:break
        if step%12000==0:
            pos=best.copy()
            cost=low
        a,b=np.random.randint(83),np.random.randint(83)
        if a==b:continue
        old=score_sides(pos,rel,a,b)
        pos[a],pos[b]=pos[b],pos[a]
        new=cost-old+score_sides(pos,rel,a,b)
        if new<low:
            low=new;best=pos.copy()
        temp=.035+.45*(1-step%12000/12000)**2
        if new<=cost or np.random.rand()<np.exp((cost-new)/temp):cost=new
        else:pos[a],pos[b]=pos[b],pos[a]
    return best,low

if __name__=="__main__":
    corpus=here.parent/"data/corpus.json"
    recfile=here/"naugam_two_card_tree/actual1.json"
    prior=here/"naugam_guard_extension_refit.json"
    record=json.loads(recfile.read_bytes())
    rows=[r[1:] for r in json.loads(corpus.read_bytes())["full"].values()]
    assert rows==record["rows"]
    temp=Path(tempfile.gettempdir())/"eyes_n2006_pair"
    native.HERE=temp
    lib=native.lib()
    def build(rows,pairs):
        tree=native.tree(rows,(83,33,8,41));m=lib.maps_new(83,33,8,41)
        try:
            def one(pair):return native.native(lib,tree,m,*pair)[1]
            with ThreadPoolExecutor(12) as pool:return list(pool.map(one,pairs))
        finally:lib.maps_free(m)
    pairs=list(combinations(range(83),2))
    control=json.loads(prior.read_bytes())["result"]["12"]["physical_deck"]
    pos=np.array([control.index(i) for i in range(83)])
    prefixes=[rows[i][:n] for i,n in [(0,61),(1,61),(6,54),(8,54)]]
    check=build(prefixes,pairs[::37])
    for (a,b),bits in zip(pairs[::37],check):
        j=83*pos[a]+pos[b];assert bits[j//8] & (1<<int(j%8))
    packed=b''.join(build(rows,pairs))
    assert sha256(packed).hexdigest()==record["relations_sha256"]
    matrices=np.unpackbits(np.frombuffer(packed,np.uint8),bitorder="little").reshape(len(pairs),-1)[:,:83*83].reshape(-1,83,83)
    rel=np.zeros((83,83,83,83),dtype=np.int8)
    for (a,b),mat in zip(pairs,matrices):rel[a,b]=mat;rel[b,a]=mat.T
    result=[]
    seek(pos,rel,2006)
    with ThreadPoolExecutor(12) as pool:
        for deck,low in pool.map(lambda s:seek(pos,rel,s),range(2006,2030)):
            assert low==sum(not m[deck[a],deck[b]] for (a,b),m in zip(pairs,matrices))
            result.append((low,deck.tolist()))
    low,positions=min(result)
    physical=np.argsort(positions).tolist()
    fails=[]
    for row in rows:
        d=physical.copy()
        for i,c in enumerate(row,1):
            h=d.index(c)
            if h>=41:break
            j=(h+33)%83;d[h],d[j]=d[j],d[h];d=d[-8:]+d[:-8]
        else:i=None
        fails.append(i)
    print(low,sum(x==0 for x,_ in result),fails,flush=True)
    files=[Path(__file__),corpus,prior,recfile,here/"naugam_two_card_tree/run.py",here/"naugam_two_card_tree/project.c"]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(violated=low,perfect_runs=sum(x==0 for x,_ in result),physical_deck=physical,first_failure_raw=fails,control_count=len(check),table_hash=record["relations_sha256"],coordinates="Common raw1 reset, all nine full bodies 1027 cells. No PT ties, target exposed. 24 seeded searches capped at 180000 swaps each; choose minimum violations then lexicographic position array.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
